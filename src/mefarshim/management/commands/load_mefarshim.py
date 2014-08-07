from django.conf import settings
from django.core.management.base import NoArgsCommand, CommandError
from django.db import transaction
from mefarshim.models import Perush, Parshan
import os
from text.models import Book, Verse
from text.templatetags.bibletags import heb_num
from bs4 import BeautifulSoup

__author__ = 'zmbq'

class Command(NoArgsCommand):
    help = "Load all Mefarshim data to the database"

    def delete_all(self):
        Perush.objects.all().delete()
        Parshan.objects.all().delete()

    def load_book(self, book, dir):
        def parse_filename(filename):
            # Filename is chapter_verse.html
            base = os.path.splitext(filename)[0]
            parts = base.split('_')
            return int(parts[0]), int(parts[1])

        for filename in os.listdir(dir):
            chapter, number = parse_filename(filename)
            verse = Verse.objects.get(book=book, chapter=chapter, number=number)
            pathname = os.path.join(dir, filename)
            with open(pathname, "rb") as file:
                data = file.read()
            soup = BeautifulSoup(data, from_encoding='UTF-8')
            self.load_verse(verse, soup)

    @transaction.atomic
    def load_verse(self, verse, soup):
        self.stdout.write(soup.prettify())
        # Look for section headers - h2 and h3s
        headers = soup.find_all('h2')
        for header in headers:
            self.stdout.write(header.getText())

    def handle_noargs(self, **options):
        self.delete_all()

        for book_dir in os.listdir(settings.MEFARSHIM_TEXT_ROOT):
            if book_dir[0] == '.':
                continue
            book_path = os.path.join(settings.MEFARSHIM_TEXT_ROOT, book_dir)
            if os.path.isdir(book_path):
                try:
                    book = Book.objects.get(name=book_dir)
                except Book.DoesNotExist:
                    raise CommandError("Can't find book for directory '%s'" % book_dir)
                self.load_book(book, book_path)