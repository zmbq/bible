from optparse import make_option
import tarfile
from io import StringIO
from django.core.management.base import NoArgsCommand, CommandError
from django.db import transaction
from mefarshim.models import Perush, Parshan
import os
from text.models import Book, Verse
from bs4 import BeautifulSoup, NavigableString
from text.templatetags.bibletags import heb_to_num

__author__ = 'zmbq'

mefarshim = {}

def improve_soup():
    NavigableString.getText = lambda self: str(self)
    NavigableString.prettify = lambda self: str(self)

WIKI_NAMES = {'תהלים': 'תהילים',
              'דה״י א': 'דברי הימים א',
              'דה״י ב': 'דברי הימים ב',
              'ישעיה': 'ישעיהו',}

BOOKS = {book.name: book for book in Book.objects.all()}

class Command(NoArgsCommand):
    help = "Load all Mefarshim data to the database"
    option_list = NoArgsCommand.option_list + (
        make_option('-a', '--archive', action='store', help='Archive containing the Wikisource pages'),
        make_option('-f', '--file', action='store', help='Load from one file'),
        make_option('-b', '--book', action='store', help='Only process one book (use mamre_code)'),
    )

    def delete_all(self):
        Perush.objects.all().delete()
        Parshan.objects.all().delete()

    def clean_perush(self, html):
        """
        Clean the perush:

        1. Fix links to wikisource - use the {% verse_link %} django tag instead of an actual URL
        2. Add the verse-link class to spans surrounding verse links.
        """

        def get_link_data(link, text):
            words = text.split()
            if not words:
                return None
            book_name = WIKI_NAMES.get(words[0], words[0])
            if book_name in ('להלן', 'לקמן',):
                book_name = self.current_verse.book.name
            elif book_name=='שם':
                if not self.last_link_data:
                    return None
                if len(words)==1:
                    return self.last_link_data
                else:
                    book_name = self.last_link_data['book'].name
            if book_name in ['שמואל', 'מלכים', 'שיר'] and len(words)>=2:
                book_name += ' ' + words[1]
                words = [book_name] + words[2:]
            elif book_name=='דברי' and len(words)>=3:
                book_name += ' ' + words[1] + ' ' + words[2]
                words = [book_name] + words[3:]
            try:
                book = BOOKS[book_name]
            except KeyError:
                # Unknown book, could be to the Mishnah or Gemorah.
                self.stderr.write('Unknown book %s' % book_name)
                return None
            if len(words)==1:
                return {'book': book}
            try:
                chapter = heb_to_num(words[1])
            except ValueError:
                return None
            if len(words)==2:
                return {'book': book, 'chapter': chapter}
            else:
                try:
                    number = heb_to_num(words[2])
                except ValueError:
                    return None
                return {'book': book, 'chapter': chapter, 'number': number}

        def get_link_verse(link, data):
            if not data:
                return 'http://he.wikisource.org%s' % link['href'] # Return the absolutized link
            if not 'chapter' in data:
                return '{%% book-link %s %%}' % data['book']
            if not 'number' in data:
                return '{%% chapter-link %s %d %%}' % (data['book'].name, data['chapter'])
            return '{%% verse-link %s %d %d %%}' % (data['book'].name, data['chapter'], data['number'])


        def add_link_span(soup, link):
            prev = link.prevSibling
            if isinstance(prev, NavigableString):
                s = str(prev).strip()
                if len(s) and s[-1] == '(':
                    prev.string = s[:-1]
            next = link.nextSibling
            if isinstance(next, NavigableString):
                s = str(next).strip()
                if len(s) and s[0]==')':
                    next.string = s[1:]

            span = soup.new_tag(name='span')
            span['class'] = 'verse-link'
            span.append(soup.new_string('('))
            link.insert_before(span)
            link = link.extract()
            span.append(link)
            span.append(soup.new_string(')'))

        soup = BeautifulSoup(html)
        for link in soup.find_all("a"):
            if link.has_attr('title'):
                data = get_link_data(link, link['title'].strip())
            else:
                data = None
            if not data:
                data = get_link_data(link, link.getText().strip())
            self.last_link_data = data
            link['href'] = get_link_verse(link, data)
            del link['title']

            span = link.parent
            if span.name!='span':
                add_link_span(soup, link)
            else:
                del span['style']
                span['class'] = 'verse-link'

        return soup.prettify()

    def save_perush(self, name, verse, perush):
        parshan = mefarshim.get(name, None)
        if not parshan:
            parshan = Parshan(name=name)
            parshan.save()
            mefarshim[name] = parshan

        perush = Perush(parshan=parshan, verse=verse, perush=perush)
        perush.save()

    @transaction.atomic
    def load_mefarshim(self, verse, soup):
        headers = soup.find_all('span', class_='mw-headline')
        done = {'מקרא', 'תרגום', 'מצודות'}
        for header in headers:
            if header.parent.name not in ('h2', 'h3'): # Sometimes the span is in a hidden h1 tag
                continue
            title = header.next.getText().strip()
            if title in done:
                continue
            self.last_link_data = None # Each mefaresh has his own references (this is useful for "sham" references)
            tag = header.find_next('div')
            tag = tag.find_next_sibling('p')
            perush = StringIO('<div class="perush">\n')
            while tag and tag.name!='div':
                perush.write(tag.prettify())
                tag = tag.nextSibling
            perush.write('\n</div>')

            perush = self.clean_perush(perush.getvalue())

            self.save_perush(title, verse, perush)
            done.add(title)

    def load_cantillation(self, verse, soup):
        verse.cantillation_text = None
        title = soup.find(name='small', text='עם טעמים:')
        if title:
            span = title.find_next('span')
            if span:
                verse.cantillation_text = span.getText()
        verse.save()



    def get_verse(self, fullname):
        # Full name is .../book_name/chapter_verse.html
        path, filename = os.path.split(fullname)
        if filename[0]=='.':
            return None
        rest, book_dir = os.path.split(path)
        basename, ext = os.path.splitext(filename)
        if ext.lower()!='.html':
            raise ValueError("Invalid extension %s, .html expected" % ext)

        parts = basename.split('_')
        chapter, number = int(parts[0]), int(parts[1])
        book = Book.objects.get(name=book_dir)
        return Verse.objects.get(book=book, chapter=chapter, number=number)


    def load_stream(self, name, stream):
        self.current_verse = self.get_verse(name)
        if not self.current_verse: # This isn't a verse file
            return

        if self.only_book and self.only_book!=self.current_verse.book.name:
            return

        data = stream.read()
        soup = BeautifulSoup(data)
        self.stdout.write('%s...' % self.current_verse, ending='')
        self.stdout.flush()
        self.load_cantillation(self.current_verse, soup)
        self.load_mefarshim(self.current_verse, soup)
        self.stdout.write('')
        self.stdout.flush()

    def handle_noargs(self, **options):
        improve_soup()

        if not options['archive'] and not options['file'] or \
            options['archive'] and options['file']:
            raise CommandError("Please specify either --archive or --file")

        if options['book']:
            self.only_book = Book.objects.get(mamre_code=options['book']).name
        else:
            self.only_book = None

        if options['archive']:
            with tarfile.open(options['archive']) as tar:
                self.delete_all()
                while True:
                    next = tar.next()
                    if not next:
                        break
                    if not next.isfile():
                        continue
                    stream = tar.extractfile(next)
                    self.load_stream(next.name, stream)
        else:
            with open(options['file'], 'rb') as stream:
                self.delete_all()
                self.load_stream(options['file'], stream)
