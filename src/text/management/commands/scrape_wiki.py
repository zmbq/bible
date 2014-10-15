from optparse import make_option
from time import sleep
from urllib.error import HTTPError
from urllib.parse import quote_from_bytes
from urllib.request import urlopen
from django.conf import settings
from django.core.management.base import NoArgsCommand
import errno
from text.models import Book
import os.path
import os
from text.templatetags.bibletags import heb_num

__author__ = 'zmbq'

rescrape = False

WIKI_NAMES = {'תהילים': 'תהלים',}
BASE_URL = 'he.wikisource.org/wiki'

BASE_DIR = os.path.join(settings.BIBLE_ROOT, 'wiki')
VOWELS_DIR = os.path.join(BASE_DIR, 'vowels')
CENTALLATION_DIR = os.path.join(BASE_DIR, 'cantellation')

class Command(NoArgsCommand):
    help = 'Download the Bible text from WikiText'

    option_list = NoArgsCommand.option_list + (
        make_option('-r', '--rescrape', action='store_true', dest='rescrape', default=False,
                    help='Rescrape everything, not just what we don''t have'),
    )

    def get_chapter_path(self, book, chapter, type):
        if type!='vowels' and type!='cantellation':
            raise ValueError('Type must be vowels or cantellation')
        return os.path.join(BASE_DIR, type, book.name, heb_num(chapter) + ".html")

    def get_chapter_url(self, book, chapter, type):
        if type!='vowels' and type!='cantellation':
            raise ValueError('Type must be vowels or cantellation')
        heb_type = 'שורות' if type=='vowels' else 'טעמים'
        wiki_name = WIKI_NAMES.get(book.name, book.name)
        url = '%s/%s_%s/%s' % (BASE_URL, wiki_name, heb_num(chapter), heb_type)
        encoded = url.encode('windows-1255')
        quoted = quote_from_bytes(encoded)
        return 'http://' + quoted

    def scrape_chapter(self, book, chapter, type):
        path = self.get_chapter_path(book, chapter, type)
        if os.path.exists(path) and not rescrape:
            return True

        url = self.get_chapter_url(book, chapter, type)
        try:
            with urlopen(url) as u:
                bytes = u.read()
            sleep(0.5)
        except HTTPError as ex:
            if ex.code==404:
                return False
            else:
                raise ex

        try:
            os.makedirs(os.path.dirname(path))
        except OSError as ex:
            if ex.errno != errno.EEXIST:
                raise

        with open(path, "wb") as f:
            f.write(bytes)
        return True

    def scrape_book(self, book):
        chapter = 1
        while True:
            self.stdout.write('%s %s...' % (book.name, heb_num(chapter)), ending='')
            self.stdout.flush()
            did_vowels = self.scrape_chapter(book, chapter, 'vowels')
            did_cantellation = self.scrape_chapter(book, chapter, 'cantellation')

            if did_vowels!=did_cantellation:
                raise ValueError("%s %s - Vowels %s, Cantellation %s" % book.name, heb_num(chapter), did_vowels, did_cantellation)
            if not did_vowels: # Done
                break
            chapter += 1
            self.stdout.write(chr(0x2713))
            self.stdout.flush()

    def handle_noargs(self, **options):
        global rescrape
        rescrape = options['rescrape']

        for book in Book.objects.all():
            self.scrape_book(book)
        self.stdout.write('Done')
