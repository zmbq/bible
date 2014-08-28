from django.db import models
from django.db.models import Max
from text.templatetags.bibletags import heb_num


class Book(models.Model):
    mamre_code = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Verse(models.Model):
    book = models.ForeignKey(Book)
    chapter = models.IntegerField()
    number = models.IntegerField()
    vowel_text = models.CharField(max_length=1024)
    plain_text = models.CharField(max_length=1024)
    cantillation_text = models.CharField(max_length=1024, null=True)

    @property
    def display_text(self):
        return self.cantillation_text or self.vowel_text or self.plain_text

    @property
    def hebrew_number(self):
        return heb_num(self.number)

    @property
    def hebrew_chapter(self):
        return heb_num(self.chapter)

    @property
    def title(self):
        return "%s %s %s" % (self.book.name, self.hebrew_chapter, self.hebrew_number)

    def get_next(self):
        try:
            return Verse.objects.get(book=self.book, chapter=self.chapter, number=self.number + 1)
        except Verse.DoesNotExist:
            return Verse.objects.get(book=self.book, chapter=self.chapter+1, number=1)

    def get_prev(self):
        if self.number > 1:
            return Verse.objects.get(book=self.book, chapter=self.chapter, number=self.number - 1)
        if self.chapter == 1:
            raise Verse.DoesNotExist("No previous verse in the book")
        max_verse = Verse.objects.filter(book=self.book, chapter=self.chapter-1).aggregate(Max('number'))['number__max']
        return Verse.objects.get(book=self.book, chapter=self.chapter-1, number=max_verse)


    def __str__(self):
        return '%s %d %d' % (self.book, self.chapter, self.number)

    class Meta:
        unique_together = ('book', 'chapter', 'number',)

class Parasha(models.Model):
    name = models.CharField(max_length=40, unique=True)
    book = models.ForeignKey(Book, related_name='parashot')
    pairing = models.IntegerField()  # 0 - No pair, 1 - First in pair, 2 - Second in pair

    @property
    def first_verse(self):
        return self.sections.get(section='1').first_verse

    @property
    def last_verse(self):
        return self.sections.get(section='8').last_verse

PARASHA_SECTIONS = (('1', 'ראשון'),
                    ('2', 'שני'),
                    ('3', 'שלישי'),
                    ('4', 'רביעי'),
                    ('5', 'חמישי'),
                    ('6', 'שישי'),
                    ('7', 'שביעי'),
                    ('8', 'מפטיר'),
                    ('H', 'הפטרה'))

SECTION_DICT = dict(PARASHA_SECTIONS)

class ParashaSection(models.Model):
    parasha = models.ForeignKey(Parasha, related_name='sections')
    section = models.CharField(max_length=1, choices=PARASHA_SECTIONS)
    first_verse = models.ForeignKey(Verse, related_name='+')
    last_verse = models.ForeignKey(Verse, related_name='+')

    @property
    def name(self):
        return SECTION_DICT[self.section]