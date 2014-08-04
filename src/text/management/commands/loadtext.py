from django.conf import settings
from django.core.management.base import NoArgsCommand, CommandError
from django.db import transaction
from text.models import Verse, Book
from bs4 import BeautifulSoup, NavigableString
import os.path
import re
import glob

__author__ = 'zmbq'

class Command(NoArgsCommand):
    help = 'Load all the bible text into the database'

    def clear_db(self):
        self.stdout.write("Clearing database")
        Verse.objects.all().delete()
        Book.objects.all().delete()

    href_re = re.compile('t(?P<number>\d\d)(?P<division>.)?01\.htm')

    def read_book_index(self):
        index_path = os.path.join(settings.TEXT_ROOT, 'vowels/t0.htm')
        soup = BeautifulSoup(open(index_path, encoding='windows-1255'))
        links = soup.find_all('a', href=self.href_re)
        return links

    def load_book_names(self):
        book_links = self.read_book_index()
        for link in book_links:
            match = re.match(self.href_re, link['href'])
            number = match.group('number')
            division = match.group('division')=='a'
            name = link.getText()
            if name == 'יהושוע':
                name = 'יהושע'
            if not division:
                b = Book(name=name, mamre_code=number)
                b.save()
            else:
                b = Book(name=name + ' א', mamre_code=number+'a')
                b.save()
                b = Book(name=name + ' ב', mamre_code=number+'b')
                b.save()

    def get_num_chapters(self, book):
        path = os.path.join(settings.TEXT_ROOT, "vowels")
        pattern = '%s/t%s??*.htm' % (path, book.mamre_code)
        chapter_names = glob.glob(pattern)
        return len(chapter_names)

    def get_chapter_html(self, book, num):
        tens = int(num / 10)
        ones = num % 10
        if tens > 9:
            tens = chr(ord('a') + (tens-10))
        else:
            tens = str(tens)
        filename = 't%s%s%s.htm' % (book.mamre_code, tens, ones)
        path = os.path.join(settings.TEXT_ROOT, "vowels/%s" % filename)
        with open(path, encoding='windows-1255') as file:
            text = file.read()
        text = text.replace('<BR>', '')
        return text

    def strip_vowels(self, text):
        # Remove the paragraph marks
        if text[-3:] in ('{פ}', '{ס}'):
            stripped = text[:-3]
        else:
            stripped = text

        # Now take only the Hebrew characters - no vowels, no punctuation, no nothing
        stripped = [c for c in stripped if not 1425<=ord(c)<=1479]
        stripped = ''.join(stripped)

        # Now break into words on punctuation
        words = re.split('\W+', stripped)
        words = [word for word in words if word.strip()]

        # And unite again with spaces
        stripped = ' '.join(words)

        return stripped

    def load_chapter(self, book, num):
        self.stdout.write('\n\n%s %02d\n===================\n' % (book.name, num))
        soup = BeautifulSoup(self.get_chapter_html(book, num))
        start = soup.find('a', {'name':'1'})
        cur = start.findNext('b') # Now we're at the <b> of the first verse
        number = 1
        while cur:
            if cur.name!='b':
                raise CommandError("Out of sync!")
            verse = cur.getText().strip()
            self.stdout.write(verse)
            cur = cur.nextSibling
            while cur.name=='a':  # Some comments inside the text
                cur = cur.nextSibling
            text = ''
            while cur:
                if cur.name=='a':
                    if not cur.has_key('title'):
                        break
                    cur = cur.nextSibling
                    continue
                if isinstance(cur, NavigableString):
                    text += str(cur).strip()
                else:
                    text += cur.getText().strip()
                cur = cur.nextSibling
            self.stdout.write(text)
            if not cur:
                break
            # Another <a name=...>
            cur = cur.nextSibling.nextSibling

            v = Verse(book=book, chapter=num, number=number, type='V', text=text)
            v.save()
            no_vowels = self.strip_vowels(text)
            v = Verse(book=book, chapter=num, number=number, type='P', text=no_vowels)
            v.save()
            number += 1

    def load_book(self, book):
        for chapter_num in range(1, 1+self.get_num_chapters(book)):
            self.load_chapter(book, chapter_num)

    def handle_noargs(self, **options):
        with transaction.atomic():
            self.clear_db()
            self.load_book_names()
            for book in Book.objects.all():
                self.load_book(book)