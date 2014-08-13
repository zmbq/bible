# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('text', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='verse',
            name='cantillation_text',
            field=models.CharField(max_length=1024, null=True),
            preserve_default=True,
        ),
    ]
