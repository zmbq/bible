from optparse import make_option
import tarfile
from io import StringIO
from django.core.management.base import NoArgsCommand, CommandError
from django.db import transaction
from mefarshim.models import Perush, Mefaresh
import os
from mefarshim.parser import sanitize_links
from text.models import Book, Verse
from bs4 import BeautifulSoup, Comment
from django.db import reset_queries

__author__ = 'zmbq'

parsers = {}
mefarshim = {}

stdout = None
stderr = None
quiet = False

class Parser:
    def create_perush(self, verse, mefaresh_name, htmlIO):
        try:
            mefaresh = mefarshim[mefaresh_name]
        except KeyError:
            raise ValueError("Can't find Mefaresh %s" % mefaresh_name)
        perush = Perush(mefaresh=mefaresh, verse=verse, perush=htmlIO.getvalue())
        return perush

    def gather_until(self, current, until_tags, output):
        while current and not current.name in until_tags:
            output.write(current.prettify())
            current = current.nextSibling
        return current

class StandardParser(Parser):
    def __init__(self, name):
        self.name = name

    def parse(self, header, verse):
        html = StringIO()
        tag = header.find_next('div')
        while tag and tag.name not in ['p', 'dl', 'ul']:
            tag = tag.nextSibling
        self.gather_until(tag, ('div', 'h2',), html)
        yield self.create_perush(verse, self.name, html)

class RashiParser(Parser):
    def parse(self, header, verse):
        html = StringIO()
        tag = header.find_next('div')
        tag = tag.find_next_sibling('p')
        tag = self.gather_until(tag, ('div',), html)
        yield self.create_perush(verse, 'רש"י', html)

        # Siftey Hahamim is after Rashi, in a specific div:
        # <div class="NavFrame">
        #    <div class="NavHead" />
        #    <div class='NavContent">
        #        <h3>...</h3> (Title - siftey hahamim)
        #        <div...>...</div> (Wiki edit text)
        #        <p>...</p>    (The perush itself)
        #        <p>...</p>
        #        etc...
        if not tag:
            return
        try:
            if not 'NavFrame' in tag['class']:
                return
        except KeyError:
            return

        nav_content = tag.find('div', class_='NavContent')
        if nav_content:
            # Content is <h3>siftey hahamic</h3><div>edit-wiki</div><p>text</p><p>...
            start = nav_content.find('h3').find_next_sibling('div').find_next_sibling('p') # Move to the <p>
            html = StringIO()
            self.gather_until(start, ('div',), html)
            yield self.create_perush(verse, 'שפתי חכמים', html)


class MalbimParser(Parser):
    def parse(self, header, verse):
        html = StringIO()
        tag = header.find_next('div').find_next_sibling('p')
        tag = self.gather_until(tag, ('div',), html)

        # The Malbim also has a Bior Milot - which is part of the perush. Allow it
        if tag:
            subheader = tag.find_next('span')
            if subheader.getText()=='ביאור המילות':
                html.write(tag.prettify())
                tag = tag.nextSibling
                self.gather_until(tag, ('div', ), html)

        yield self.create_perush(verse, 'מלבי"ם', html)

class MetsudotParser(Parser):
    def parse(self, header, verse):
        mefaresh_start = header.find_next('h3')
        while mefaresh_start and mefaresh_start.name=='h3':
            span = mefaresh_start.find('span')
            if not span:  # Something is fishy here
                stderr.write('Malformed Metsudot in %s' % verse)
                return
            mefaresh_name = mefaresh_start.find('span').getText()
            perush_start = mefaresh_start.nextSibling;
            html = StringIO()
            self.gather_until(perush_start, ('h3', 'div'), html)
            yield self.create_perush(verse, mefaresh_name, html)
            mefaresh_start = mefaresh_start.nextSibling
            while mefaresh_start and not mefaresh_start.name in ('h3', 'div'):
                mefaresh_start = mefaresh_start.nextSibling
            # Start over with the next mtsuda

class StrangeFormatParser(StandardParser):
    """ A parser for the strangley formatted pages, such as Yona 1 4
     ( http://he.wikisource.org/wiki/%D7%9E%22%D7%92_%D7%99%D7%95%D7%A0%D7%94_%D7%90_%D7%93 )
    """
    def parse(self, header, verse):
        html = StringIO()
        tag = header
        while tag and tag.name not in ['p', 'dl', 'ul']:
            tag = tag.next
        self.gather_until(tag, ('div', 'h2', 'noscript'), html)
        try:
            yield self.create_perush(verse, self.name, html)
        except ValueError:  # No such mefaresh, just ignore
            pass


def init_mefarshim():
    def add(name, parser=None, *names):
        nonlocal count
        if not parser:
            parser = StandardParser(name)
        parsers[name] = parser

        if not names:
            names = [name]
        for name in names:
            if name in mefarshim: # Two parses may process the same mefaresh
                continue
            mefaresh = Mefaresh(name=name, order=count)
            count+=1
            mefaresh.save()
            mefarshim[name] = mefaresh

    count = 0
    Mefaresh.objects.all().delete()
    add('רש"י', RashiParser(), 'רש"י', 'שפתי חכמים')
    add('רמב"ן')
    add('אבן עזרא')
    add('רשב"ם')
    add('כלי יקר')
    add('אור החיים')
    add('ספורנו')
    add('תולדות אהרן')
    add('רד"ק')
    add('רלב"ג')
    add('רבינו בחיי בן אשר')
    add('ילקוט שמעוני')
    add('בעל הטורים')
    add('מלבי"ם', MalbimParser(), 'מלבי"ם')
    add('מדרש מכילתא')
    add('מדרש ספרא')
    add('מדרש ספרי')
    add('מדרש רבה')
    add('דון יצחק אברבנאל')
    add('העמק דבר')
    add('מנחת שי')
    add('מפרשי רש"י')

    # The Metsudot - sometimes appearing under the title Metsudot, and sometime (Tehilim 107 23-24)
    add('מצודות', MetsudotParser(), 'מצודת דוד', 'מצודת ציון')
    add('מצודת דוד')
    add('מצודת ציון')

class Command(NoArgsCommand):
    help = "Load all Mefarshim data to the database"
    option_list = NoArgsCommand.option_list + (
        make_option('-a', '--archive', action='store', help='Archive containing the Wikisource pages'),
        make_option('-f', '--file', action='store', help='Load from one file'),
        make_option('-b', '--book', action='store', help='Only process one book (use book code)'),
        make_option('-m', '--memory', action='store_true', help='Show memory usage information'),
        make_option('-q', '--quiet', action='store_true', help="Don't show progress information"),
    )

    def delete_all(self):
        Perush.objects.all().delete()
        Mefaresh.objects.all().delete()

    def remove_comments(self, soup):
        # From here: http://stackoverflow.com/a/3507360/871910
        comments = soup.findAll(text=lambda text:isinstance(text, Comment))
        [comment.extract() for comment in comments]

    def load_mefarshim(self, verse, soup):
        strange_format = soup.find(name='div', id='toctitle')
        translations = len(soup.findAll(text='תרגום'))
        if translations>2:
            # Some pages (http://he.wikisource.org/wiki/%D7%9E%22%D7%92_%D7%93%D7%91%D7%A8%D7%99_%D7%94%D7%99%D7%9E%D7%99%D7%9D_%D7%90_%D7%90_%D7%90)
            # have both the ordinary and strange versions. These pages have at least 3 translations - one in the ordinary version,
            # one for the TOC and one for the duplicate version.
            #
            # In these pages, we just take the ordinary perushim, and ignore the second part
            strange_format = None # Use the normal parsers
            if not quiet:
                self.stdout.write('DUPLICATE ', ending='')
        if strange_format and not quiet:
            self.stdout.write('STRANGE ', ending='')
        headers = soup.find_all('span', class_='mw-headline')
        ignore = {'מקרא', 'תרגום'}
        done = set()
        for header in headers:
            if header.parent.name not in ('h2'): # Sometimes the span is in a hidden h1 tag
                continue

            title = header.next.getText().strip()
            if title in ignore:
                continue

            parser = parsers.get(title, None)
            if not parser:
                stderr.write("Can't find parser for %s" % title)
                continue
            if strange_format:
                # Replace with the StrangeFormatParser. Do this after getting the ordinary parser
                # to make sure the mefaresh exists.
                parser = StrangeFormatParser(title)

            for perush in parser.parse(header, verse) or []:
                if perush.mefaresh in done:
                    stderr.write('Mefaresh %s appears twice in %s' % (perush.mefaresh.name, verse))
                    continue
                perush.perush = sanitize_links(perush.perush)
                perush.save()
                done.add(perush.mefaresh)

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
        try:
            book = Book.objects.get(name=book_dir)
        except Book.DoesNotExist:
            raise ValueError("Can't locate book %s" % book_dir)
        return Verse.objects.get(book=book, chapter=chapter, number=number)


    def load_stream(self, name, stream):
        self.current_verse = self.get_verse(name)
        if not self.current_verse: # This isn't a verse file
            return

        if self.only_book and self.only_book!=self.current_verse.book.name:
            return

        data = stream.read()
        soup = BeautifulSoup(data)
        if not quiet:
            self.stdout.write('%s...' % self.current_verse, ending='')
        self.stdout.flush()
        self.remove_comments(soup)
        self.load_cantillation(self.current_verse, soup)
        self.load_mefarshim(self.current_verse, soup)
        if not quiet:
            self.stdout.write('')
        self.stdout.flush()

    def handle_noargs(self, **options):
        global stdout, stderr, quiet
        stdout = self.stdout
        stderr = self.stderr
        quiet = options['quiet']

        init_mefarshim()
        if not options['archive'] and not options['file'] or \
            options['archive'] and options['file']:
            raise CommandError("Please specify either --archive or --file")

        if options['book']:
            self.only_book = Book.objects.get(code=options['book']).name
        else:
            self.only_book = None

        memory_trace = options['memory']
        if memory_trace:
            import objgraph
            objgraph.show_most_common_types(limit=10)
        iters = 0
        if options['archive']:
            with tarfile.open(options['archive']) as tar:
                while True:
                    next = tar.next()
                    if not next:
                        break
                    if not next.isfile():
                        continue
                    stream = tar.extractfile(next)
                    self.load_stream(next.name, stream)
                    reset_queries()
                    tar.members = [] # Free memory, as shown here: http://stackoverflow.com/a/26387270/871910
                    iters += 1
                    if iters%10==0 and memory_trace:
                        objgraph.show_growth(limit=10)
        else:
            with open(options['file'], 'rb') as stream:
                self.load_stream(options['file'], stream)
