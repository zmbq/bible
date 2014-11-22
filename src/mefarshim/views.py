from django.core.urlresolvers import reverse
from django.shortcuts import render, get_object_or_404

# Create your views here.
from django.views.generic.base import ContextMixin, View
from mefarshim.models import Perush
from text.generic import ChapterView
from text.models import Book, Verse, Parasha
from text.templatetags.bibletags import heb_num


class MefarshimView(ChapterView):
    view_name = 'mefarshim_view'
    template_name = 'mefarshim/mikraot.html'

    def augment_verses(self):
        for verse in self.verses:
            verse.perushim = Perush.objects.filter(verse=verse).order_by('mefaresh__order')

class ParashaView(View):
    view_name = 'parashot_view'
    template_name = 'mefarshim/parashot.html'

    def all_parashot(self, book):
        parashot = Parasha.objects.filter(book=book).order_by('id')
        for parasha in parashot:
            parasha.url = reverse(self.view_name, kwargs={'parasha_name': parasha.name})
            yield parasha

    def all_books(self):
        books = Book.objects.all().filter(code__lte='05').order_by('code')
        for book in books:
            first_parasha = book.parashot.order_by('id')[0]
            book.url = reverse(self.view_name, kwargs={'parasha_name': first_parasha.name})
            yield book

    def build_sections(self, parasha):
        def augment_verse(verse):
            verse.perushim = Perush.objects.filter(verse=verse).order_by('mefaresh__order')
            return verse

        def build_verses(section):
            verse = augment_verse(section.first_verse)
            while verse!=section.last_verse:
                yield verse
                verse = augment_verse(verse.get_next())
            yield verse

        for section in parasha.sections.order_by('section'):
            if section.section!='H':
                section.verses = build_verses(section)
                yield section

    def get(self, request, *args, **kwargs):
        parasha = get_object_or_404(Parasha, name=kwargs['parasha_name'])
        context = {}
        context['title'] = 'פרשת %s' % parasha.name
        context['parasha'] = parasha
        context['book'] = parasha.book
        context['books'] = self.all_books()
        context['parashot'] = self.all_parashot(parasha.book)
        context['sections'] = self.build_sections(parasha)
        context['current_view'] = self.view_name

        return render(request, self.template_name, context)
