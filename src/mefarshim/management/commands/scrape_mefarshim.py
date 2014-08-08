from optparse import make_option
from time import sleep
from urllib.error import HTTPError
from urllib.parse import quote_from_bytes
from urllib.request import urlopen
from django.conf import settings
from django.core.management.base import NoArgsCommand
from text.models import Verse, Book
import os
from text.templatetags.bibletags import heb_num

__author__ = 'zmbq'

BASE_URL = 'he.wikisource.org/wiki/מ"ג'

WIKI_NAMES = {'תהילים': 'תהלים',}

class Command(NoArgsCommand):
    help = 'Scrape all mefarshim from Wikitext'

    option_list = NoArgsCommand.option_list + (
        make_option('-e', '--everything', action='store_true', dest='eve', default=False,
                    help='Scrape everything, not just what we need'),
    )

    def wiki_book_name(self, book):
        return WIKI_NAMES.get(book.name, book.name)

    def get_book_path(self, book):
        return os.path.join(settings.MEFARSHIM_TEXT_ROOT, book.name)

    def get_verse_path(self, verse):
        return os.path.join(self.get_book_path(verse.book), "%d_%d.html" % (verse.chapter, verse.number))

    def delete_all(self):
        for book in Book.objects.all():
            for filename in os.listdir(self.get_book_path(book)):
                os.remove(filename)

    def verse_exists(self, verse):
        return os.path.isfile(self.get_verse_path(verse))

    def make_folders(self):
        for book in Book.objects.all():
            path = self.get_book_path(book)
            os.makedirs(path, exist_ok=True)

    def download_verse(self, verse):
        def get_verse_url(verse):
            url = '%s_%s_%s_%s' % (BASE_URL, self.wiki_book_name(verse.book), heb_num(verse.chapter), heb_num(verse.number))
            encoded = url.encode('windows-1255')
            quoted = quote_from_bytes(encoded)
            return 'http://' + quoted

        url = None
        try:
            url = get_verse_url(verse)
            with urlopen(url) as u:
                bytes = u.read()
        except HTTPError as ex:
            if ex.code==404:
                self.stderr.write("URL %s for verse %s can't be found" % (url, verse))
                return
            else:
                raise ex

        with open(self.get_verse_path(verse), "wb") as f:
            f.write(bytes)

    def handle_noargs(self, **options):
        everything = options.get('everything', False)
        if everything:
            self.delete_all()

        self.make_folders()

        downloaded = 0
        for verse in Verse.objects.order_by('book', 'chapter', 'number'):
            if not self.verse_exists(verse):
                self.download_verse(verse)
                downloaded += 1
                self.stdout.write('%6d %s' % (downloaded, verse.title))
                sleep(1)  # Don't overrun the Wiki servers

        self.stdout.write('\nDone')