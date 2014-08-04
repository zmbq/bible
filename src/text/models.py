from django.db import models
from text.misc import num_to_heb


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

    @property
    def hebrew_number(self):
        return num_to_heb(self.number)

    @property
    def hebrew_chapter(self):
        return num_to_heb(self.chapter)

    @property
    def title(self):
        return "%s %s %s" % (self.book.name, self.hebrew_chapter, self.hebrew_number)


    def __str__(self):
        return '%s %d %d' % (self.book, self.chapter, self.number)

    class Meta:
        unique_together = ('book', 'chapter', 'number',)

class Distance(models.Model):
    verse1 = models.ForeignKey(Verse, related_name='+')
    verse2 = models.ForeignKey(Verse, related_name='+')
    distance = models.FloatField()

    def __str__(self):
        return 'dist(%s, %s)=%f' % (self.verse1, self.verse2, self.distance)
    class Meta:
        unique_together = ('verse1', 'verse2')