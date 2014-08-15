__author__ = 'zmbq'
import os
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
        'NAME': 'bible',
	'PASSWORD': '',  # Using peer authentication
    }
}

ALLOWED_HOSTS = ('bible.zmbq.com', 'zmbq.com',)
STATIC_ROOT = '/webapps/bible/static'
STATIC_URL = '/static/'
MEDIA_URL = '/media/'

# USE_X_FORWARDED_HOST = True
# FORCE_SCRIPT_NAME = '/bible'

DEBUG=False


