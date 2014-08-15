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

LOG_DIR = '/webapps/bible/log/'
LOGGING = {
    'version': 1,
    'disable_existing_loggers': True,
    'formatters': {
        'verbose': {
            'format': '%(levelname)s %(asctime)s %(module)s %(process)d %(thread)d %(message)s'
        },
        'simple': {
            'format': '%(levelname)s %(message)s'
        },
    },
    'handlers': {
        'error_log': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': os.path.join(LOG_DIR, 'django_error.log'),
            'formatter': 'verbose',
        }
    },
    'loggers': {
        'django.request': {
            'level': 'DEBUG',
            'handlers': ['error_log'],
            'propagate': True,
        },
    }
}
ALLOWED_HOSTS = ('bible.zmbq.com', 'zmbq.com',)
STATIC_ROOT = '/webapps/bible/static'
STATIC_URL = '/static/'
MEDIA_URL = '/media/'

# USE_X_FORWARDED_HOST = True
# FORCE_SCRIPT_NAME = '/bible'

DEBUG=False


