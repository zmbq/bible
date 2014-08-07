from django.core.management.base import NoArgsCommand
from text.models import Book

__author__ = 'zmbq'

class Command(NoArgsCommand):
    help = 'Fix bad book names spellings'

    # Some books are misspelled at the Mamre site. Rename them to the proper names
    fixes = (('יהושוע', 'יהושע'),
             ('דנייאל', 'דניאל'),
             ('חגיי', 'חגי'),
             ('עזרא / נחמיה א', 'עזרא'),
             ('עזרא / נחמיה ב', 'נחמיה'),
             ('קוהלת', 'קהלת'),)

    def handle_noargs(self, **options):
        for fix in self.fixes:
            try:
                book = Book.objects.get(name=fix[0])
                book.name = fix[1]
                book.save()
                self.stdout.write('Fixed %s' % book.name)
            except Book.DoesNotExist:
                pass # Already fixed this
        self.stdout.write('Done')
