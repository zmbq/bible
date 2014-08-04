import copy
from django.core.urlresolvers import reverse
from django.db.models import Max
from django.shortcuts import render, get_object_or_404, redirect

# Create your views here.
from text.misc import num_to_heb
from text.models import Book, Verse, Distance


def show_chapter(request, book, chapter):
    book = get_object_or_404(Book, mamre_code=book)
    chapter = int(chapter)
    verses = Verse.objects.filter(book=book, chapter=chapter).order_by('number')
    context = dict(
        title = '%s %s' % (book.name, num_to_heb(chapter)),
        verses = verses
    )
    if chapter>1:
        context['prev_url'] = reverse(show_chapter, kwargs={'book':book.mamre_code, 'chapter': chapter-1})
    if Verse.objects.filter(book=book, chapter=chapter+1):
        context['next_url'] = reverse(show_chapter, kwargs={'book':book.mamre_code, 'chapter': chapter+1})
    return render(request, "text/chapter.html", context)

def similar(request, threshold):
    if threshold:
        threshold = float(threshold)
    else:
        threshold = 10.0
    similarities = Distance.objects.filter(distance__lt=threshold+0.5).order_by('verse1__book', 'verse1__chapter', 'verse1__number')
    return render(request, "text/similarities.html", { 'similarities': similarities })

def compare_chapter(request, book, chapter):
    def load_similarities(book, chapter):
        result = {}
        similarities = Distance.objects.filter(distance__lt=41, verse1__book=book, verse1__chapter=chapter)
        for sim in similarities:
            verse_number = sim.verse1.number
            if not verse_number in result or result[verse_number].distance < sim.distance:
                result[verse_number] = sim
        return result

    def increment_similarity(sim):
        new_sim = Distance(distance = 100.0)
        new_sim.verse1 = Verse.objects.get(book=sim.verse1.book, chapter=sim.verse1.chapter, number=sim.verse1.number+1)
        new_sim.verse2 = Verse.objects.get(book=sim.verse2.book, chapter=sim.verse2.chapter, number=sim.verse2.number+1)
        return new_sim

    def fill_blanks(verses):
        last_sim = None
        in_sequence = False
        for i in range(len(verses)):
            if verses[i].similarity:
                if not in_sequence: # Started a new similarity sequence.
                    if last_sim:  # This is not the first sequence - fill the blanks
                        if i-last_sim==verses[i].similarity.verse2.number-verses[last_sim].similarity.verse2.number:
                            for j in range(last_sim+1, i):
                                verses[j].similarity = increment_similarity(verses[j-1].similarity)
                    in_sequence = True
                last_sim = i
            else:
                in_sequence = False

    def load_chapters(book):
        max_chapter = Verse.objects.filter(book=book).aggregate(Max('chapter'))['chapter__max']
        chapters = []
        for num in range(1, max_chapter+1):
            chapter_dict = dict(
                num = num,
                name = num_to_heb(num),
                url=reverse(compare_chapter, kwargs={'book': book.mamre_code, 'chapter': num})
            )
            chapters.append(chapter_dict)
        return chapters

    book = get_object_or_404(Book, mamre_code=book)
    chapter = int(chapter)
    verses = list(Verse.objects.filter(book=book, chapter=chapter).order_by('number'))

    similarities = load_similarities(book, chapter)
    for verse in verses:
        verse.similarity = similarities.get(verse.number, None)
    fill_blanks(verses)

    books = Book.objects.all().order_by('mamre_code')
    chapters = load_chapters(book)

    context = dict(
        title = '%s %s' % (book.name, num_to_heb(chapter)),
        verses = verses,
        books = books,
        chapters = chapters,
        book = book,
        chapter_heb = num_to_heb(chapter),
    )
    if chapter>1:
        context['prev_url'] = reverse(compare_chapter, kwargs={'book':book.mamre_code, 'chapter': chapter-1})
    if Verse.objects.filter(book=book, chapter=chapter+1):
        context['next_url'] = reverse(compare_chapter, kwargs={'book':book.mamre_code, 'chapter': chapter+1})
    return render(request, "text/compare_chapter.html", context)

def default(request):
    return redirect(compare_chapter, book='01', chapter=1)