""" Parse the Mefarshim HTML and do something with it """
from logging import getLogger
from urllib.parse import unquote
from bs4 import NavigableString, BeautifulSoup, Comment
from django.core.urlresolvers import reverse
from mefarshim.views import MefarshimView
from text.models import Book, Verse
from text.templatetags.bibletags import heb_to_num, heb_num

__author__ = 'zmbq'

WIKI_NAMES = {'תהלים': 'תהילים',
              'דה״י א': 'דברי הימים א',
              'דה״י ב': 'דברי הימים ב',
              'ישעיה': 'ישעיהו',
              'ירמיה': 'ירמיהו',
}

BOOKS = {book.name: book for book in Book.objects.all()}

def sanitize_links(html):
    """
    Sanitize the links on a perush:

    1. Links to other verses are modified so they link to our site.
    2. Links with 'action=edit' are removed, leaving only their text
    3. Relative links are made absolute - pointing to the wiki-source site, and opening in a new frame.
    """

    def parse_verse_ref(text):
        """
        Parses a  verse ref (book_chapter_verse) to a (book, chapter, verse) tuple. Sometimes the the chapter and
        verse are missing from the text. Some book names may contain _
        :param text: The text to parse
        :return: (book, chapter, verse). Raises a ValueError if the text isn't legal
        """
        if text[:4]=='מ"ג_':  # This is an unwanted prefix in unapproved pages
            text = text[4:]
        parts = text.split('_')
        book_name = parts[0]
        if parts[0] in ['שמואל', 'מלכים', 'שיר'] and len(parts) > 1:
            book_name = book_name + ' ' + parts[1]
            parts = [book_name] + parts[2:]
        elif book_name == 'דברי' and len(parts) > 2:
            book_name += ' ' + parts[1] + ' ' + parts[2]
            parts = [book_name] + parts[3:]
        book_name = WIKI_NAMES.get(book_name, book_name)
        try:
            book = BOOKS[book_name]
        except KeyError:
            raise ValueError("Unknown book %s" % book_name)

        chapter = verse = None
        if len(parts) > 1:
            chapter = heb_to_num(parts[1])
            if not Verse.objects.filter(book=book, chapter=chapter):
                raise ValueError("Illegal chapter %s in book %s" % (parts[1], book))

        if len(parts) > 2:
            verse = heb_to_num(parts[2])
            try:
                Verse.objects.get(book=book, chapter=chapter, number=verse)
            except Verse.DoesNotExist:
                raise ValueError("Illegal verse %s in chapter %s of book %s" % (parts[2], parts[1], book))
        return book, chapter, verse

    def parse_verse_link(url):
        """
        Parses a link to a verse:
            /wiki/book_chapter_verse
            /w/index.php?title=book_chapter_verse\&...
        """
        if url[:6]=='/wiki/':
            if url[6:14]=='קטגוריה:': # It appears in some links, and has no meaning to us
                return parse_verse_ref(url[14:])
            return parse_verse_ref(url[6:])
        if url[:19]=='/w/index.php?title=':
            title_end = url.find('&')
            if title_end==-1:
                title_end = len(url)
            text = url[19:title_end]
            return parse_verse_ref(text)


    ABSOLUTE_LINK = 0
    VERSE_LINK = 1
    RELATIVE_LINK = 2
    DELETABLE_LINK = 3

    def get_link_info(link):
        url = link['href']
        url = unquote(url)
        if url[:5] == 'http:':
            return ABSOLUTE_LINK, url
        try:
            book, chapter, verse = parse_verse_link(url)
            return VERSE_LINK, (book, chapter, verse)
        except:
            pass
        if 'action=edit' in url:
            return DELETABLE_LINK, url
        return RELATIVE_LINK, url

    def modify_link(old_link):
        link_type, extra = get_link_info(old_link)
        if link_type==DELETABLE_LINK:
            return soup.new_string(old_link.getText())
        if link_type==RELATIVE_LINK:
            extra = 'http://he.wikisource.org%s' % extra
        if link_type in (RELATIVE_LINK, ABSOLUTE_LINK):
            tag = soup.new_tag(name='a', href=extra, target='gedolot_external')
            tag.contents.append(soup.new_string(old_link.getText()))
            return tag

        # VERSE_LINK, then
        url = reverse(MefarshimView.view_name, kwargs={'book': extra[0].mamre_code, 'chapter': extra[1] or 1})
        url += '#%s' % heb_num(extra[2] or 1)
        tag = soup.new_tag(name='a', href=url)
        tag['class'] = 'verse-link'
        text = extra[0].name
        if extra[1]:
            text += ' ' + heb_num(extra[1])
        if extra[2]:
            text += ' ' + heb_num(extra[2])
        tag.contents.append(soup.new_string(text))
        return tag

    soup = BeautifulSoup(html)
    for link in soup.find_all("a"):
        new_link = modify_link(link)
        link.replace_with(new_link)

    return soup.prettify()

def improve_soup():
    """
    NavigableString doesn't have some handy methods, which requires us to write code such as:
        if isinstance(tag, NavigableString):
            text = str(tag)
        else:
            text = tag.getText()

    To save all this trouble, we just add getText and prettify to NavigableString, so we don't need
    to worry about it later
    """
    NavigableString.getText = lambda self: str(self)
    NavigableString.prettify = lambda self: str(self)
improve_soup()
