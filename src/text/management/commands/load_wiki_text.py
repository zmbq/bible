from optparse import make_option
import tarfile
from bs4 import BeautifulSoup
from django.core.management.base import NoArgsCommand, CommandError
from django.db import reset_queries
import os.path
import re
from text.models import Book, Verse
from text.templatetags.bibletags import heb_to_num

__author__ = 'zmbq'

class Command(NoArgsCommand):
    help = 'Load the verses from the Wiki scraped files'

    option_list = NoArgsCommand.option_list + (
        make_option('-a', '--archive', action='store', help='Archive containing the Wikisource pages'),
        make_option('-f', '--file', action='store', help='Load from one file'),
        make_option('-e', '--vowels', action='store_true', help='Load the vowels'),
        make_option('-c', '--cantellation', action='store_true', help='Load the cantellation'),
    )

    def split_path(self, path):
        head, tail = os.path.split(path)
        if not head:
            return [tail]
        elif not tail:
            return [head]


        return self.split_path(head) + [tail]

    def get_path_info(self, path):
        """
        Returns (book, chapter, type) from pathname
        """
        parts = self.split_path(path)
        parts = parts[-3:]
        type = parts[0]
        book = Book.objects.get(name=parts[1])
        chapter = heb_to_num(parts[2][:-5]) # Remove the trailing .html
        return book, chapter, type

    def load_stream(self, name, stream):
        book, chapter, type= self.get_path_info(name)
        if type!=self.type:
            return
        self.stdout.write('%s %s ' % (book.name, chapter), ending='')
        self.stdout.flush()
        data = stream.read()
        soup = BeautifulSoup(data)
        if type=='vowels':
            self.load_vowels(book, chapter, soup)
        else:
            self.load_cantellation(book, chapter, soup)
        self.stdout.write(chr(0x2713))
        self.stdout.flush()

    def id_to_str(self, id):
        """
        Converts HTML element ID to string.
        The ID is the UTF-8 encoded string, with each byte encoded as '.XX' with XX being the byte's value

        For example, .D7.90 is א

        :param id: The ID
        :return: Decoded string
        """
        if len(id)%3!=0:
            raise ValueError("Id %s length must be a multiple of 3" % id)
        num_chars = int(len(id)/3)
        bytes = bytearray(num_chars)
        for i in range(num_chars):
            one_char = id[i*3:i*3+3]
            if one_char[0]!='.':
                raise ValueError("Can't decode " + id + ", missing dot")
            hex = one_char[1:3]
            bytes[i] = int(hex, 16)

        decoded = bytes.decode('utf-8')
        return decoded

    def strip_vowels(self, text):
        # Remove the {?} marks, no need for them in plain text
        stripped = re.sub('\{.\}', '', text)

        # Now take only the Hebrew characters - no vowels, no punctuation, no nothing
        stripped = [c for c in stripped if not 1425<=ord(c)<=1479]
        stripped = ''.join(stripped)

        # Now break into words on punctuation
        self.split = re.split('\W+', stripped)
        words = self.split
        words = [word for word in words if word.strip()]

        # And unite again with spaces
        stripped = ' '.join(words)

        return stripped

    def load_vowels(self, book, chapter, soup):
        content_div = soup.find(id='mw-content-text')
        verse_divs = content_div.find_all(name='div')
        for verse_div in verse_divs:
            # HTML looks like this:
            # <div id="verse number in UTF-8">
            #   <p>
            #      <span...><a...>verse number</a></span>
            #      <span...>verse text</span>
            #   </p>
            # </div>
            verse_number = self.id_to_str(verse_div['id'])
            spans = verse_div.find_all(name='span')
            if len(spans)!=2:
                raise ValueError("Expected 2 spans")
            verse_text = spans[1].text

            verse = Verse(book=book, chapter=chapter, number=heb_to_num(verse_number), )
            verse.plain_text = self.strip_vowels(verse_text)
            verse.vowel_text = verse_text
            verse.save()

    def load_cantellations(selfself, book, chapter, soup):
        pass

    def handle_noargs(self, **options):
        if not options['archive'] and not options['file'] or \
            options['archive'] and options['file']:
            raise CommandError("Please specify either --archive or --file")

        if not options['vowels'] and not options['cantellation'] or \
            options['vowels'] and options['cantellation']:
            raise CommandError("Please specify either --vowels or --cantellation")

        self.type = 'vowels' if options['vowels'] else 'cantellation'
        self.stdout.write('Clearing all verses')
        Verse.objects.all().delete()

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
        else:
            with open(options['file'], 'rb') as stream:
                self.load_stream(options['file'], stream)
