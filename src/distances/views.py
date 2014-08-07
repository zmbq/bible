from django.core.urlresolvers import reverse
from django.db.models import Max
from django.shortcuts import render, get_object_or_404
from distances.models import Distance
from text.models import Verse, Book
from text.templatetags.bibletags import heb_num


def similar(request, threshold):
    if threshold:
        threshold = float(threshold)
    else:
        threshold = 10.0
    similarities = Distance.objects.filter(distance__lt=threshold+0.5).order_by('verse1__book', 'verse1__chapter', 'verse1__number')
    return render(request, "distances/similarities.html", { 'similarities': similarities })


def compare_chapter(request, book, chapter):
    def load_similarities(book, chapter):
        result = {}
        similarities = Distance.objects.filter(distance__lt=31, verse1__book=book, verse1__chapter=chapter)
        for sim in similarities:
            sim.certainty = 'sure'
            verse_number = sim.verse1.number
            if not verse_number in result or result[verse_number].distance < sim.distance:
                result[verse_number] = sim
        return result

    def increment_similarity(sim, delta=1):
        if not delta in (1,-1,):
            raise ValueError("Delta must be 1 or -1")

        new_sim = Distance(distance = 100.0)
        new_sim.verse1 = Verse.objects.get(book=sim.verse1.book, chapter=sim.verse1.chapter, number=sim.verse1.number+delta)
        try:
            new_sim.verse2 = Verse.objects.get(book=sim.verse2.book, chapter=sim.verse2.chapter, number=sim.verse2.number+delta)
        except Verse.DoesNotExist:
            if delta==1: # First verse of next chapter
                new_sim.verse2 = Verse.objects.get(book=sim.verse2.book, chapter=sim.verse2.chapter+1, number=1)
            else: # Last verse of previous chapter
                last_verse_number = Verse.objects.filter(book=sim.verse2.book, chapter=sim.verse2.chapter-1).aggregate(Max('number'))['number__max']
                new_sim.verse2 = Verse.objects.get(book=sim.verse2.book, chapter=sim.verse2.chapter-1, number=last_verse_number)
        return new_sim

    def get_similarity_ranges(verses):
        """
        Returns a list of tuples of ranges of similarities - a range is [i,j) meaning verses[i] through verses[j-1] are
        similar to some other verse.
        """
        ranges = []
        in_sequence = False
        range_first = None
        for i in range(len(verses)):
            if verses[i].similarity:
                if not in_sequence: # Starting a range
                    range_first = i
                    in_sequence = True
            else:
                if in_sequence: # End of range
                    ranges.append((range_first, i))
                    in_sequence = False
        if in_sequence: # Add the last sequence if it includes the chapter's end
            ranges.append((range_first, len(verses)))
        return ranges

    def fill_gaps(verses):
        """
        Fills the gaps between verses. If verse 5 and 8 are similar to verse 10 and 13 of another chapter,
        we make verses 6 and 7 similar to 11 and 12 of that chapter
        :param verses: The verses with similarities
        :return: Nothing, verses are changed in place
        """
        ranges = get_similarity_ranges(verses)
        for i in range(1, len(ranges)):
            # The gap is (start_gap, end_gap) (open range)
            start_gap = ranges[i-1][1] - 1
            end_gap = ranges[i][0]

            start_verse = verses[start_gap]
            end_verse = verses[end_gap]

            if start_verse.similarity.verse2.book==end_verse.similarity.verse2.book \
                and start_verse.similarity.verse2.chapter==end_verse.similarity.verse2.chapter \
                and end_verse.similarity.verse2.number - start_verse.similarity.verse2.number == end_gap-start_gap:
                # The We can fill the verses in betweens
                for j in range(start_gap+1, end_gap):
                    new_sim = increment_similarity(verses[j-1].similarity)
                    new_sim.certainty = 'unsure'
                    verses[j].similarity = new_sim

    def fill_surroundings(verses):
        """
        Look at the first range and the last range. If they're long enough, add similarities before the first range
        and after the last range
        :return: verses are modified in place
        """

        ranges = get_similarity_ranges(verses)
        if not ranges:
            return

        # First range - fill before the start
        if ranges[0][1]-ranges[0][0] > 1:  # At least 2 verses to add more similarities
            for i in range(ranges[0][0]-1, -1, -1):
                try:
                    new_sim = increment_similarity(verses[i+1].similarity, -1)
                    new_sim.certainty = 'estimate'
                    verses[i].similarity = new_sim
                except Verse.DoesNotExist:  # Can't fill any further
                    break

        # Last range - fill past end (can be the same as the first range, that's alright)
        if ranges[-1][1]-ranges[-1][0] > 2:
            for i in range(ranges[-1][1], len(verses)):
                try:
                    new_sim = increment_similarity(verses[i-1].similarity, 1)
                    new_sim.certainty = 'estimate'
                    verses[i].similarity = new_sim
                except Verse.DoesNotExist: # Can't fill any further
                    break

    def load_chapters(book):
        max_chapter = Verse.objects.filter(book=book).aggregate(Max('chapter'))['chapter__max']
        chapters = []
        for num in range(1, max_chapter+1):
            chapter_dict = dict(
                num = num,
                name = heb_num(num),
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
    fill_gaps(verses)
    fill_surroundings(verses)

    books = Book.objects.all().order_by('mamre_code')
    chapters = load_chapters(book)

    context = dict(
        title = '%s %s' % (book.name, heb_num(chapter)),
        verses = verses,
        books = books,
        chapters = chapters,
        book = book,
        chapter_heb = heb_num(chapter),
    )
    if chapter>1:
        context['prev_url'] = reverse(compare_chapter, kwargs={'book':book.mamre_code, 'chapter': chapter-1})
    if Verse.objects.filter(book=book, chapter=chapter+1):
        context['next_url'] = reverse(compare_chapter, kwargs={'book':book.mamre_code, 'chapter': chapter+1})
    return render(request, "distances/compare_chapter.html", context)
