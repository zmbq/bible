from django.conf.urls import patterns, include, url
import text.views, distances.views

urlpatterns = patterns('',
    # Examples:
    # url(r'^$', 'src.views.home', name='home'),
    # url(r'^blog/', include('blog.urls')),

    url(r'^read/(?P<book>\d\d.?)/(?P<chapter>\d+)$', distances.views.compare_chapter),
    url(r'^$', text.views.default),
)
