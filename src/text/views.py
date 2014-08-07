import copy
from django.core.urlresolvers import reverse
from django.db.models import Max
from django.shortcuts import render, get_object_or_404, redirect

# Create your views here.
from text.models import Book, Verse
from text.templatetags.bibletags import heb_num


def show_chapter(request, book, chapter):
    book = get_object_or_404(Book, mamre_code=book)
    chapter = int(chapter)
    verses = Verse.objects.filter(book=book, chapter=chapter).order_by('number')
    context = dict(
        title = '%s %s' % (book.name, heb_num(chapter)),
        verses = verses
    )
    if chapter>1:
        context['prev_url'] = reverse(show_chapter, kwargs={'book':book.mamre_code, 'chapter': chapter-1})
    if Verse.objects.filter(book=book, chapter=chapter+1):
        context['next_url'] = reverse(show_chapter, kwargs={'book':book.mamre_code, 'chapter': chapter+1})
    return render(request, "text/chapter.html", context)

def default(request):
    return redirect("distances.views.compare_chapter", book='01', chapter=1)