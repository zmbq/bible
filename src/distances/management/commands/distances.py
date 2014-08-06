from optparse import make_option
from django.core.management.base import NoArgsCommand
from distances.models import Distance
from text.models import Verse
import Levenshtein

__author__ = 'zmbq'

class Command(NoArgsCommand):
    help = "Calculate edit distances between book verses"

    option_list = NoArgsCommand.option_list + (
        make_option('--threshold', action='store', dest='threshold', help='Maximum distance to store in database'),
    )

    def find_distance(self, t1, t2):
        dist = Levenshtein.distance(t1, t2)
        factor = ((len(t1) + len(t2)) / 2.0) ** 1.5
        return dist / factor * 1000.0

    def handle_noargs(self, **options):
        verses = list(Verse.objects.all())
        Distance.objects.all().delete()
        threshold = float(options['threshold'] or '100.0')

        similarities = []
        count = 0
        total = int(len(verses)**2 / 2)
        self.stdout.write("Comparing %s pairs" % format(total, ',d'))
        for i in range(len(verses)-1):
            v1 = verses[i]
            for j in range(i+1, len(verses)):
                v2 = verses[j]
                count += 1
                if count % 400000 == 0:
                    self.stdout.write('\b\b\b\b\b\b\b\b\b\b\b\b%s' % format(count, ',d'), ending='')
                    self.stdout.flush()

                dist = self.find_distance(v1.plain_text, v2.plain_text)
                if dist<=threshold:
                    obj = Distance(verse1=v1, verse2=v2, distance=dist)
                    similarities.append(obj)
                    obj = Distance(verse1=v2, verse2=v1, distance=dist)
                    similarities.append(obj)
                    if len(similarities) >= 1000:
                        self.stdout.write('\nWriting 1000')
                        Distance.objects.bulk_create(similarities)
                        similarities = []

        if similarities:
            Distance.objects.bulk_create(similarities)
