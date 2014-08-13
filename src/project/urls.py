from django.conf.urls import patterns, url
from distances.views import DistanceView
from mefarshim.views import MefarshimView

urlpatterns = patterns('',
    url(r'^compare/(?P<book>\d\d.?)/(?P<chapter>\d+)$', DistanceView.as_view(), name=DistanceView.view_name),
    url(r'^gedolot/(?P<book>\d\d.?)/(?P<chapter>\d+)$', MefarshimView.as_view(), name=MefarshimView.view_name),
)
