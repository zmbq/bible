from django.db import models
from text.models import Verse


class Mefaresh(models.Model):
    name = models.CharField(max_length=40, unique=True)
    order = models.IntegerField(unique=True)  # Order of appearance

class Perush(models.Model):
    mefaresh = models.ForeignKey(Mefaresh)
    verse = models.ForeignKey(Verse, related_name='-')
    perush = models.TextField()

    class Meta:
        unique_together = ('mefaresh', 'verse',)
