from django.conf.urls import patterns, include, url
from django.contrib import admin
import text.views

urlpatterns = patterns('',
    # Examples:
    # url(r'^$', 'src.views.home', name='home'),
    # url(r'^blog/', include('blog.urls')),

    url(r'^admin/', include(admin.site.urls)),
    url(r'^chapter/(?P<book>\d\d.?)/(?P<chapter>\d+)$', text.views.show_chapter),
    url(r'^compare/(?P<book>\d\d.?)/(?P<chapter>\d+)$', text.views.compare_chapter),
    url(r'^similar/(?P<threshold>\d*)$', text.views.similar),
)
