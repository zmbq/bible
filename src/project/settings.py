"""
Django settings for src project.

For more information on this file, see
https://docs.djangoproject.com/en/dev/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/dev/ref/settings/
"""

# Build paths inside the project like this: os.path.join(BASE_DIR, ...)
import os
BASE_DIR = os.path.dirname(os.path.dirname(__file__))


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/dev/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = '0i#9qc#g$ba7hbl#h6hu&&y7!+3s&_(s*bful+l!d(smqflif1'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

TEMPLATE_DEBUG = True

ALLOWED_HOSTS = []


# Application definition

INSTALLED_APPS = (
    'django.contrib.staticfiles',
    'text',
    'distances',
    'mefarshim',
)

MIDDLEWARE_CLASSES = (
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
)

ROOT_URLCONF = 'project.urls'

WSGI_APPLICATION = 'project.wsgi.application'


# Database is defined in local_settings.py

BIBLE_TEXT_ROOT = os.path.join(BASE_DIR, 'text/bible_text/')
MEFARSHIM_TEXT_ROOT = os.path.join(BASE_DIR, 'mefarshim/wikitext/')

# Internationalization
# https://docs.djangoproject.com/en/dev/topics/i18n/

LANGUAGE_CODE = 'he-il'
TIME_ZONE = 'Asia/Jerusalem'
USE_I18N = True
USE_L10N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/dev/howto/static-files/

STATIC_URL = '/static/'

STATICFILES_DIRS = (
    os.path.join(BASE_DIR, "project/resources"),
)

TEMPLATE_DIRS = (
    os.path.join(BASE_DIR, "project/templates"),
)

# Get more settings from local_settings.py
try:
    with open(os.path.join(BASE_DIR, 'project/local_settings.py')) as f:
        code = compile(f.read(), "local_settings.py", 'exec')
        exec(code)
except IOError:
    pass

