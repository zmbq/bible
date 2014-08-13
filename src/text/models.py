from django.db import models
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


    def __str__(self):
        return '%s %d %d' % (self.book, self.chapter, self.number)

    class Meta:
        unique_together = ('book', 'chapter', 'number',)
