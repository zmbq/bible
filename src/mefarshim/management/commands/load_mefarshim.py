from optparse import make_option
import tarfile
from io import StringIO
from django.core.management.base import NoArgsCommand, CommandError
from django.db import transaction
from mefarshim.models import Perush, Parshan
import os
from mefarshim.parser import sanitize_links
from text.models import Book, Verse
from bs4 import BeautifulSoup, NavigableString, Comment
from text.templatetags.bibletags import heb_to_num

__author__ = 'zmbq'

mefarshim = {}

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

    def save_perush(self, name, verse, perush):
        parshan = mefarshim.get(name, None)
        if not parshan:
            parshan = Parshan(name=name)
            parshan.save()
            mefarshim[name] = parshan

        perush = Perush(parshan=parshan, verse=verse, perush=perush)
        perush.save()

    def remove_comments(self, soup):
        # From here: http://stackoverflow.com/a/3507360/871910
        comments = soup.findAll(text=lambda text:isinstance(text, Comment))
        [comment.extract() for comment in comments]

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

            tag = header.find_next('div')
            tag = tag.find_next_sibling('p')
            perush = StringIO('<div class="perush">\n')
            while tag and tag.name!='div':
                perush.write(tag.prettify())
                tag = tag.nextSibling
            perush.write('\n</div>')

            perush = sanitize_links(perush.getvalue())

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
        self.remove_comments(soup)
        self.load_cantillation(self.current_verse, soup)
        self.load_mefarshim(self.current_verse, soup)
        self.stdout.write('')
        self.stdout.flush()

    def handle_noargs(self, **options):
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
