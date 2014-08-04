from django.contrib import admin

# Register your models here.
from text.models import Book, Verse


class BookAdmin(admin.ModelAdmin):
    list_display = ('mamre_code', 'name')
admin.site.register(Book, BookAdmin)

def book_name(verse):
    return verse.book.name

class VerseAdmin(admin.ModelAdmin):
    list_display = (book_name, 'chapter', 'number', 'vowel_text')
admin.site.register(Verse, VerseAdmin)