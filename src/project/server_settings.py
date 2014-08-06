__author__ = 'zmbq'
import os
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3', # Add 'postgresql_psycopg2', 'mysql', 'sqlite3' or 'oracle'.
        'NAME': '../db/bible',                      # Or path to database file if using sqlite3.
    }
}

ALLOWED_HOSTS = ('server.zmbq.com', 'zmbq.com',)
STATIC_ROOT = '/webapps/bible/static'
STATIC_URL = '/bible/static/'
MEDIA_URL = '/bible/media/'

USE_X_FORWARDED_HOST = True
FORCE_SCRIPT_NAME = '/bible'

DEBUG=False


