from optparse import make_option
from django.core.management.base import NoArgsCommand
from django.db import transaction
from text.models import Verse, Distance, Book
import Levenshtein

__author__ = 'zmbq'

class Command(NoArgsCommand):
    help = "Calculate edit distances between book verses"

    option_list = NoArgsCommand.option_list + (
        make_option('--all', action='store_true', dest='all', help='Compare everything to everything'),
        make_option('--book1', action='store', dest='book1', help='First book to compare'),
        make_option('--book2', action='store', dest='book2', help='Second book to compare'),
        make_option('--threshold', action='store', dest='threshold', help='Maximum distance to store in database'))

    def find_distance(self, t1, t2):
        dist = Levenshtein.distance(t1, t2)
        factor = ((len(t1) + len(t2)) / 2.0) ** 1.5
        return dist / factor * 1000.0

    def handle_noargs(self, **options):
        if options['all']:
            Distance.objects.all().delete()
            verses1 = list(Verse.objects.all())
            verses2 = verses1
        else:
            book1 = Book.objects.get(mamre_code=options['book1'])
            book2 = Book.objects.get(mamre_code=options['book2'])
            verses1 = list(Verse.objects.filter(book=book1))
            verses2 = list(Verse.objects.filter(book=book2))
            Distance.objects.filter(verse1__book=book1, verse2__book=book2).delete()
            Distance.objects.filter(verse1__book=book2, verse2__book=book1).delete()

        threshold = float(options['threshold'] or '100.0')

        similarities = []
        count = 0
        total = len(verses1) * len(verses2)
        self.stdout.write("Comparing %s pairs" % format(total, ',d'))
        for v1 in verses1:
            for v2 in verses2:
                count += 1
                if count % 400000 == 0:
                    self.stdout.write('\b\b\b\b\b\b\b\b\b\b\b\b%s' % format(count, ',d'), ending='')
                    self.stdout.flush()

                if v1==v2:
                    continue
                dist = self.find_distance(v1.plain_text, v2.plain_text)
                if dist<=threshold:
                    obj = Distance(verse1=v1, verse2=v2, distance=dist)
                    similarities.append(obj)
                    if len(similarities) > 10000:
                        Distance.objects.bulk_create(similarities)
                        similarities = []

        Distance.objects.bulk_create(similarities)