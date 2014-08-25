from django.core.management.base import NoArgsCommand, CommandError
from django.db import transaction
from text.models import ParashaSection, Parasha, Verse

__author__ = 'zmbq'


# List of parshiot. Each parasha looks like this:
#   (Name, pairing-mode (0, 1, 2),
#       [first-first-verse, second-first-verse, third-first-verse, ... seventh-first-verse, maftir-first-verse],
#       [haftarah-first-verse, haftara-last-verse])
#
# Each verse is a tuple: (book-mamre-code, chapter number, verse number)
#
# The maftir of each parasha ends at the first of the next parasha, or at the end of the book if there's no next parasha
#
# Each parasha is checked to make sure it's in one book. The haftara is also checked to be in one book

parshiot = (('בראשית', 0,
             [('01', 1, 1), ('01', 2, 5), ('01', 2, 9), ('01', 2, 15), ('01', 3, 2), ('01', 3, 12), ('01', 3, 19), ('01', 4, 1)],
             [('06', 1, 1), ('06', 1, 12)]),
)


class Command(NoArgsCommand):
    help = 'Set up the parshiot in the database'

    def load_verse(self, tuple):
        return Verse.objects.get(book__mamre_code=tuple[0], chapter=tuple[1], number=tuple[2])

    def check_verses(self, verses, num_expected):
        """
        Make sure all verses are from the same book, and are ordered correctly
        """
        if len(verses)!=num_expected:
            raise ValueError("Expected %d verses and not %d" % (num_expected, len(verses)))
        book = verses[0][0]
        chapter = 0
        number = 0
        for verse in verses:
            if verse[0]!=book:
                raise ValueError("Only one book is allowed")
            if verse[1] < chapter:
                raise ValueError("Verses not ordered properly")
            if verse[1]==chapter and verse[2] <= number:
                raise ValueError("Verses not ordered properly")
            chapter = verse[1]
            number = verse[2]

    def add_parasha(self, parasha, next_parasha):
        name = parasha[0]
        pairing = parasha[1]
        if pairing not in [0,1,2]:
            raise ValueError("Illegal pairing - %s is not 0, 1 or 2" % pairing)
        try:
            self.check_verses(parasha[2], 8)
        except ValueError as ve:
            raise ValueError("Bad list of section verses: %s" % ve)
        try:
            self.check_verses(parasha[3], 2)
        except ValueError as ve:
            raise ValueError("Bad list of haftarah verses: %s" % ve)




    @transaction.atomic
    def handle_noargs(self, **options):
        ParashaSection.objects.all().delete()
        Parasha.objects.all().delete()

        for i in range(len(parshiot)):
            parasha = parshiot[i]
            next_parasha = parshiot[i+1] if i < len(parshiot)-1 else None
            try:
                self.add_parasha(parasha, next_parasha)
            except Exception as ex:
                raise CommandError("Can't handle parasha %s: %s" % (parasha[0], ex))