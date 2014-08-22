from django.shortcuts import render, get_object_or_404

# Create your views here.
from mefarshim.models import Perush
from text.generic import ChapterView
from text.models import Book, Verse

class MefarshimView(ChapterView):
    view_name = 'mefarshim_view'
    template_name = 'mefarshim/mikraot.html'

    def augment_verses(self):
        for verse in self.verses:
            verse.perushim = Perush.objects.filter(verse=verse).order_by('mefaresh__order')
        pass

