from django.db import models
from text.models import Verse


class Parshan(models.Model):
    name = models.CharField(max_length=40)

class Perush(models.Model):
    parshan = models.ForeignKey(Parshan)
    verse = models.ForeignKey(Verse, related_name='perushim')
    perush = models.TextField()

    class Meta:
        unique_together = ('parshan', 'verse',)
