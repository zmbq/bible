from collections import namedtuple
from django.core.management.base import NoArgsCommand, CommandError
from django.db import transaction
from text.models import ParashaSection, Parasha, Verse, Book

__author__ = 'zmbq'


# List of parshiot. Each parasha looks like this:
#   (Name, pairing-mode (0, 1, 2), book-name
#       [first-start-verse, second-start-verse, ... seventh-start-verse, maftir-start-verse, mafter-end-verse],
#       mafter-book-name, [maftir-start-verse, maftir-end-verse])
#
# Each verse is two numbers (not a tuple, for ease of typing): chapter number, verse number


ParashaInfo = namedtuple('ParashaInfo', ['name', 'pairing', 'book', 'sections', 'haftarah_book', 'haftara'])
parshiot = [
    ParashaInfo('בראשית', 0,
        'בראשית',
        [1, 1, 2, 5, 2, 9, 2, 15, 3, 2, 3, 12, 3, 19, 4, 1, 6, 8],
        'ישעיהו', [42, 5, 43, 10],
)]


class Command(NoArgsCommand):
    help = 'Set up the parshiot in the database'

    def check_verses(self, verses, num_expected):
        """
        Check that there are num_expected verses, which are ordered correctly
        """
        if len(verses)!=num_expected * 2:
            raise ValueError("Expected %d verses (%d elements) and not %d elements" % (num_expected, num_expected*2, len(verses)))

        past_chapter, past_number = 0, 0
        for i in range(0, len(verses), 2):
            chapter, number = verses[i], verses[i+1]
            if chapter < past_chapter or chapter==past_chapter and number <= past_number:
                raise ValueError("Verses out of order")

    def load_verses(self, book, verse_indices):
        if len(verse_indices) % 2 != 0:
            raise ValueError("Expected an even number of verse elements")
        if not len(verse_indices):
            raise ValueError("No verses supplied")
        verses = []
        for i in range(0, len(verse_indices), 2):
            verses.append(Verse.objects.get(book=book, chapter=verse_indices[i], number=verse_indices[i+1]))
        return verses

    @transaction.atomic
    def add_parasha(self, parasha):
        p = Parasha()
        p.name = parasha.name
        p.pairing = parasha.pairing
        if p.pairing not in [0,1,2]:
            raise ValueError("Illegal pairing - %s is not 0, 1 or 2" % p.pairing)
        p.book = Book.objects.get(name=parasha.book)

        self.check_verses(parasha.sections, 9)
        section_verses = self.load_verses(p.book, parasha.sections)
        haftara_book = Book.objects.get(name=parasha.haftarah_book)
        self.check_verses(parasha.haftara, 2)
        haftara_verses = self.load_verses(haftara_book, parasha.haftara)

        # Everything has been loaded properly, time to save data to the database
        # We are running under a transaction, so no worries about partial updates
        p.save()
        # Sections
        for i in range(7):
            section = ParashaSection(parasha=p,
                                     section = str(i+1),
                                     first_verse=section_verses[i],
                                     last_verse=section_verses[i+1].get_prev())
            section.save()
        section = ParashaSection(parasha=p, section='8', first_verse=section_verses[7], last_verse=section_verses[8])
        section.save()

        # Haftara
        section = ParashaSection(parasha=p, section='H', first_verse=haftara_verses[0], last_verse=haftara_verses[1])
        section.save()


    @transaction.atomic
    def handle_noargs(self, **options):
        ParashaSection.objects.all().delete()
        Parasha.objects.all().delete()

        for parasha in parshiot:
            try:
                self.add_parasha(parasha)
            except Exception as ex:
                raise CommandError("Can't handle parasha %s: %s" % (parasha.book, ex), ex)