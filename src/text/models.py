from django.db import models

class Book(models.Model):
    mamre_code = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

VERSE_TYPES = (('P', 'Plain'),
               ('V', 'Vowels'),
               ('C', 'Cantellion'),)

class Verse(models.Model):
    book = models.ForeignKey(Book)
    chapter = models.IntegerField()
    number = models.IntegerField()
    type = models.CharField(max_length=3, choices=VERSE_TYPES)
    text = models.CharField(max_length=1024)

    def __str__(self):
        return '%s %d %d' % (self.book, self.chapter, self.number)

    class Meta:
        unique_together = ('book', 'chapter', 'number', 'type',)

class Distance(models.Model):
    verse1 = models.ForeignKey(Verse, related_name='+')
    verse2 = models.ForeignKey(Verse, related_name='+')
    distance = models.FloatField()

    def __str__(self):
        return 'dist(%s, %s)=%f' % (self.verse1, self.verse2, self.distance)
    class Meta:
        unique_together = ('verse1', 'verse2')