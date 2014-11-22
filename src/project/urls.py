from django.conf.urls import patterns, url
from django.views.generic import RedirectView, TemplateView
from distances.views import DistanceView
from mefarshim.views import MefarshimView, ParashaView
from text.models import Parasha

urlpatterns = patterns('',
    url(r'^compare/(?P<book>\d\d.?)/(?P<chapter>\d+)$', DistanceView.as_view(), name=DistanceView.view_name),
    url(r'^compare/$', RedirectView.as_view(url='/compare/01/1', permanent=False), name='start_compare'),
    url(r'^gedolot/(?P<book>\d\d.?)/(?P<chapter>\d+)$', MefarshimView.as_view(), name=MefarshimView.view_name),
    url(r'^gedolot/$', RedirectView.as_view(url='/gedolot/01/1', permanent=False), name='start_gedolot'),
    url(r'^parashot/(?P<parasha_name>.+)', ParashaView.as_view(), name=ParashaView.view_name),
    url(r'^parashot/$', RedirectView.as_view(url='/parashot/%s' % Parasha.objects.get(name='בראשית').name, permanent=False), name='start_parashot'),
    url(r'^$', TemplateView.as_view(template_name='home.html')),
)
