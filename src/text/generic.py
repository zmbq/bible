from django.core.urlresolvers import reverse
from django.db.models import Max
from django.shortcuts import get_object_or_404, render
from django.views.generic import View
from django.views.generic.base import ContextMixin
from text.models import Verse, Book
from text.templatetags.bibletags import heb_num

__author__ = 'zmbq'

class ChapterView(View, ContextMixin):
    view_name = 'name of view'
    template_name = 'name of template'

    def augment_verses(self, book, chapter, verses):
        raise NotImplementedError("Please implement %s.augment_verses" % self.__class__)

    def load_chapters(self, book):
        max_chapter = Verse.objects.filter(book=book).aggregate(Max('chapter'))['chapter__max']
        chapters = []
        for num in range(1, max_chapter+1):
            chapter_dict = dict(
                num = num,
                name = heb_num(num),
                url=reverse(self.view_name, kwargs={'book': book.mamre_code, 'chapter': num})
            )
            chapters.append(chapter_dict)
        return chapters

    def get_context_data(self, **kwargs):
        context = super(ChapterView, self).get_context_data(**kwargs)
        context['book'] = self.book
        context['verses'] = self.verses
        context['title'] = "%s %s" % (self.book.name, heb_num(self.chapter))
        context['books'] = Book.objects.all().order_by('mamre_code')
        context['chapters']= self.load_chapters(self.book)
        context['chapter_heb'] = heb_num(self.chapter)
        context['current_view'] = self.view_name

        if self.chapter>1:
            context['prev_url'] = reverse(self.view_name, kwargs={'book':self.book.mamre_code, 'chapter': self.chapter-1})
        if Verse.objects.filter(book=self.book, chapter=self.chapter+1):
            context['next_url'] = reverse(self.view_name, kwargs={'book':self.book.mamre_code, 'chapter': self.chapter+1})

        return context

    def get(self, request, *args, **kwargs):
        self.book = get_object_or_404(Book, mamre_code=kwargs['book'])
        self.chapter = int(kwargs['chapter'])
        self.verses = Verse.objects.filter(book=self.book, chapter=self.chapter).order_by('number')

        self.augment_verses()
        context = self.get_context_data()

        return render(request, self.template_name, context)
