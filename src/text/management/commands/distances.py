from optparse import make_option
from django.core.management.base import NoArgsCommand
from text.models import Verse, Distance, Book
import Levenshtein

__author__ = 'zmbq'

class Command(NoArgsCommand):
    help = "Calculate edit distances between book verses"

    option_list = NoArgsCommand.option_list + (
        make_option('--book1', action='store', dest='book1', help='First book to compare'),
        make_option('--book2', action='store', dest='book2', help='Second book to compare'))

    def handle_noargs(self, **options):
        book1 = Book.objects.get(mamre_code=options['book1'])
        book2 = Book.objects.get(mamre_code=options['book2'])

        verses1 = list(Verse.objects.filter(type='P', book=book1))
        verses2 = list(Verse.objects.filter(type='P', book=book2))

        for v1 in verses1:
            for v2 in verses2:
                dist = Levenshtein.distance(v1.text, v2.text)
                self.stdout.write('%d %d %d %d %d' % (v1.chapter, v1.number, v2.chapter, v2.number, int(dist)))
