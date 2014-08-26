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
    ParashaInfo('בראשית', 0, 'בראשית',
                [1,1, 2,4, 2,20, 3,22, 4,19, 5,1, 5,25, 6,5, 6,8],
                'ישעיהו', [42, 5, 43, 10]),
    ParashaInfo('נח', 0, 'בראשית',
                [6,9, 7,1, 7,17, 8,15, 9,7, 9,15, 11,1, 11,29, 11,32],
                'ישעיהו', [54,1, 55,5]),
    ParashaInfo('לך לך', 0, 'בראשית',
                [12,1, 12,14, 13,4, 14,1, 14,21, 15,7, 17,7, 17,24, 17, 27],
                'ישעיהו', [40,27, 41,16]),
    ParashaInfo('וירא', 0, 'בראשית',
                [18,1, 18,15, 19,1, 19,21, 21,5, 21,22, 22,1, 22,20, 22,24],
                'מלכים ב', [4,1,4,37]),
    ParashaInfo('חיי שרה', 0, 'בראשית',
                [23,1, 23,17, 24,10, 24,27, 24,53, 25,1, 25,12, 25,16, 25,18],
                'מלכים א', [1,1, 1,31]),
    ParashaInfo('תולדות', 0, 'בראשית',
                [25,19, 26,6, 26,13, 26,23, 26,30, 27,28, 28,5, 28,7, 28,9],
                'מלאכי', [1,1, 2,7]),
    ParashaInfo('ויצא', 0, 'בראשית',
                [28,10, 29,1 ,29,18, 30,14, 30,28, 31,17, 31,43, 32,1, 32,3],
                'הושע', [12,13, 14,10]),
    ParashaInfo('וישלח', 0, 'בראשית',
                [32,4, 32,14, 32,31, 33,6, 34,1, 35,12, 36,20, 36,40, 36,43],
                'הושע', [11, 7, 12, 12]),
    ParashaInfo('וישב', 0, 'בראשית',
                [37,1, 37,12, 37,23, 38,1, 39,1, 39,7, 40,1, 40,20, 40,23],
                'עמוס', [2,6, 3,8]),
    ParashaInfo('מקץ', 0, 'בראשית',
                [41,1, 41,15, 41,39, 41,53, 42,19, 43,16, 43,30, 44,15, 44,17],
                'מלכים א', [3,15, 4,1]),
    ParashaInfo('ויגש', 0, 'בראשית',
                [44,18, 44,31, 45,8, 45,19, 45,28, 46,28, 47,11, 47,25, 47,27],
                'יחזקאל', [37,15,37,28]),
    ParashaInfo('ויחי', 0, 'בראשית',
                [47,28, 48,10, 48,17, 49,1, 49,19, 49,27, 50,21, 50,23, 50,26],
                'מלכים א', [2,1,2,12]),
    ParashaInfo('שמות', 0, 'שמות',
                [1,1, 1,18, 2,11, 3,1, 3,16, 4,18, 5,1, 5,22, 6,1],
                'ישעיהו', [27,6, 28,13]),
    ParashaInfo('וארא', 0, 'שמות',
                [6,2, 6,14, 6,29, 7,8, 8,7, 8,19, 9,17, 9,33, 9,35],
                'יחזקאל', [28,25,29,21]),
    ParashaInfo('בא', 0, 'שמות',
                [10,1, 10,12, 10,24, 11,4, 12,21, 12,29, 13,1, 13,14, 13,16],
                'ירמיהו', [46,13,46,28]),
    ParashaInfo('בשלח', 0, 'שמות',
                [13,17, 14,9, 14,15, 14,26, 15,27, 16,11, 17,1, 17,14, 17,16],
                'שופטים', [4,4,5,31]),
    ParashaInfo('יתרו', 0, 'שמות',
                [18,1, 18,13, 18,24, 19,1, 19,7, 19,20, 20,15, 20,19, 20,22],
                'ישעיהו', [6,1,7,6]),
    ParashaInfo('משפטים', 0, 'שמות',
                [21,1, 21,20, 22,4, 22,27, 23,6, 23,20, 23,26, 24,15, 24,18],
                'ירמיהו', [34, 8, 34, 22]),
    ParashaInfo('תרומה', 0, 'שמות',
                [25,1, 25,17, 25,31, 26,15, 26,31, 27,1, 27,9, 27,17, 27,19],
                'מלכים א', [5,26,6,13]),
    ParashaInfo('תצווה', 0, 'שמות',
               [27,20, 28,13, 28,31, 29,1, 29,19, 29,38, 30,1, 30,8, 30,10],
               'יחזקאל', [43, 10, 43, 27]),
    ParashaInfo('כי תשא', 0, 'שמות',
                [30,11, 31,18, 33,12, 33,17, 34,1, 34,10, 34,27, 34,33, 34,35],
                'מלכים א', [18,1,18,39]),
    ParashaInfo('ויקהל', 1, 'שמות',
                [35,1, 35,21, 35,30, 36,8, 36,20, 37,17, 38,1, 38,18, 38,20],
                'מלכים א', [7,40,7,50]),
    ParashaInfo('פקודי', 2, 'שמות',
                [38,21, 39,2, 39,22, 39,33, 40,1, 40,17, 40,28, 40,34, 40,38],
                'מלכים א', [7,51,8,21]),
    ParashaInfo('ויקרא', 0, 'ויקרא',
                [1,1, 1,14, 2,7, 3,1, 4,1, 4,27, 5,11, 5,24, 5,26],
                'ישעיהו', [43,21,44,23]),
    ParashaInfo('צו', 0, 'ויקרא',
                [6,1, 6,12, 7,11, 8,1, 8,14, 8,22, 8,30, 8,33, 8,36],
                'ירמיהו',[7,21,8,3]),
    ParashaInfo('שמיני', 0, 'ויקרא',
                [9,1, 9,17, 9,24, 10,12, 10,16, 11,1, 11,33, 11,45, 11,47],
                'שמואל ב', [6,1,7,17]),
    ParashaInfo('תזריע', 1, 'ויקרא',
                [12,1, 13,6, 13,18, 13,24, 13,29, 13,40, 13,55, 13,57, 13,59],
                'מלכים ב', [4,42, 5,19]),
    ParashaInfo('מצורע', 2, 'ויקרא',
                [14,1, 14,13, 14,21, 14,33, 14,54, 15,16, 15,29, 15,31, 15,33],
                'מלכים ב' ,[7,3, 7,20]),
    ParashaInfo('אחרי מות', 1, 'ויקרא',
                [16,1, 16,18, 16,25, 17,1, 17,8, 18,6, 18,22, 18,28, 18,30],
                'יחזקאל', [22,1,22,16]),
    ParashaInfo('קדושים', 2, 'ויקרא',
                [19,1, 19,15, 19,23, 19,33, 20,1, 20,8, 20,23, 20,25, 20,27],
                'עמוס', [9,7, 9,15]),
    ParashaInfo('אמור', 0, 'ויקרא',
                [21,1, 21,16, 22,17, 23,1, 23,23, 23,33, 24,1, 24,21, 24,23],
                'יחזקאל', [44,16,44,31]),
    ParashaInfo('בהר', 1, 'ויקרא',
                [25,1, 25,14, 25,19, 25,25, 25,29, 25,39, 25,47, 25,55, 26,2],
                'ירמיהו', [32, 6, 32, 27]),
    ParashaInfo('בחקתי', 2, 'ויקרא',
                [26,3, 26,6, 26,10, 27,1, 27,16, 27,22, 27,29, 27,32, 27,34],
                'ירמיהו', [16, 19, 17,14]),
    ParashaInfo('במדבר', 0, 'במדבר',
                [1,1, 1,20, 2,1, 3,1, 3,14, 3,40, 4,1, 4,17, 4,20],
                'הושע', [2,1,2,22]),
    ParashaInfo('נשוא', 0, 'במדבר',
                [4,21, 4,38, 5,1, 5,11, 7,1, 7,42, 7,72, 7,87, 7,89],
                'שופטים', [13, 2, 13,25]),
    ParashaInfo('בהעלותך', 0, 'במדבר',
                [8,1, 8,15, 9,1, 9,15, 10,11, 10,35, 11,30, 12,14, 12,16],
                'זכריה', [2,14,4,7]),
    ParashaInfo('שלח לך', 0, 'במדבר',
                [13,1, 13,21, 14,8, 14,26, 15,8, 15,17, 15,27, 15,37, 15,41],
                'יהושע', [2,1,2,24]),
    ParashaInfo('קרח', 0, 'במדבר',
                [16,1, 16,14, 16,20, 17,9, 17,16, 17,25, 18,21, 18,30, 18,32],
                'שמואל א', [11, 14, 12, 22]),
    ParashaInfo('חקת', 1, 'במדבר',
                [19,1, 19,18, 20,7, 20,14, 20,22, 21,10, 21,21, 21,34, 22,1],
                'שופטים', [11,1,11,33]),
    ParashaInfo('בלק', 2, 'במדבר',
                [22,2, 22,13, 22,21, 22,39, 23,13, 23,27, 24,14, 25,7, 25,9],
                'מיכה', [5, 6, 6,8]),
    ParashaInfo('פנחס', 0, 'במדבר',
                [25,10, 26,5, 26,52, 27,6, 28,1, 28,16, 29,12, 29,35, 30,1],
                'מלכים א', [18,46,19,21]),
    ParashaInfo('מטות', 1, 'במדבר',
                [30,2, 31,1, 31,13, 31,25, 31,42, 32,1, 32,20, 32,39, 32,42],
                'ירמיהו', [1, 1, 2, 3]),
    ParashaInfo('מסעי', 2, 'במדבר',
                [33,1, 33,11, 33,50, 34,16, 35,1, 35,9, 36,1, 36,11, 36,13],
                'ירמיהו', [2,4,2,28]),
    ParashaInfo('דברים', 0, 'דברים',
                [1,1, 1,12, 1,22, 1,39, 2,2, 2,31, 3,15, 3,20, 3,22],
                'ישעיהו', [1,1, 1,27]),
    ParashaInfo('ואתחנן', 0, 'דברים',
                [3,23, 4,5, 4,41, 5,1, 5,19, 6,4, 7,1, 7,9, 7,11],
                'ישעיהו', [40, 1, 40, 26]),
    ParashaInfo('עקב', 0, 'דברים',
                [7,12, 8,11, 9,4, 10,1, 10,12, 11,10, 11,22, 11,23, 11,25],
                'ישעיהו', [49,14, 51,3]),
    ParashaInfo('ראה', 0, 'דברים',
                [11,26, 12,11, 12,29, 14,1, 14,22, 15,1, 15,19, 16,13, 16,17],
                'ישעיהו', [54, 11, 55, 5]),
    ParashaInfo('שופטים', 0, 'דברים',
                [16,18, 17,14, 18,1, 18,6, 18,14, 19,14, 20,10, 21,7, 21,9],
                'ישעיהו', [51,12,52,12]),
    ParashaInfo('כי תצא', 0, 'דברים',
                [21,10, 21,22, 22,8, 23,8, 23,25, 24,5, 24,14, 25,17, 25,19],
                'ישעיהו', [54, 1, 54,10]),
    ParashaInfo('כי תבוא', 0, 'דברים',
                [26,1, 26,12, 26,16, 27,1, 27,11, 28,7, 29,1, 29,6, 29,8],
                'ישעיהו', [60, 1, 60, 22]),
    ParashaInfo('נצבים', 1, 'דברים',
                [29,9, 29,12, 29,15, 30,1, 30,7, 30,11, 30,15, 30,16, 30,20],
                'ישעיהו', [61, 10, 63, 9]),
    ParashaInfo('וילך', 2, 'דברים',
                [31,1, 31,4, 31,7, 31,10, 31,14, 31,20, 31,25, 31,28, 31,30],
                'הושע', [14, 2, 14, 10]),
    ParashaInfo('האזינו', 0, 'דברים',
                [32,1, 32,7, 32,13, 32,19, 32,29, 32,40, 32,44, 32,48, 32,52],
                'שמואל ב', [22, 1, 22, 51]),
    ParashaInfo('וזאת הברכה', 0, 'דברים',
                [33,1, 33,8, 33,13, 33,18, 33,22, 33,27, 34,1, 34,11, 34,12],
                'יהושע', [1,1, 1,18])
]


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
            past_chapter, past_number = chapter, number

    def load_verses(self, book, verse_indices):
        if len(verse_indices) % 2 != 0:
            raise ValueError("Expected an even number of verse elements")
        if not len(verse_indices):
            raise ValueError("No verses supplied")
        verses = []
        for i in range(0, len(verse_indices), 2):
            try:
                verses.append(Verse.objects.get(book=book, chapter=verse_indices[i], number=verse_indices[i+1]))
            except Verse.DoesNotExist:
                raise ValueError("No chapter %d verse %d in book %s" % (verse_indices[i], verse_indices[i+1], book.name))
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
                raise CommandError("Can't handle parasha %s: %s" % (parasha.name, ex), ex)