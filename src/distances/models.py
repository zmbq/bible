from django.db import models
from text.models import Verse


class Distance(models.Model):
    verse1 = models.ForeignKey(Verse, related_name='+')
    verse2 = models.ForeignKey(Verse, related_name='+')
    distance = models.FloatField()

    def __str__(self):
        return 'dist(%s, %s)=%f' % (self.verse1, self.verse2, self.distance)
    class Meta:
        unique_together = ('verse1', 'verse2')