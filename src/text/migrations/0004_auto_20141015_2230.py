# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('text', '0003_parasha_parashasection'),
    ]

    operations = [
        migrations.RenameField(
            model_name='book',
            old_name='mamre_code',
            new_name='code',
        ),
        migrations.AlterField(
            model_name='parashasection',
            name='section',
            field=models.CharField(max_length=1, choices=[('1', 'ראשון'), ('2', 'שני'), ('3', 'שלישי'), ('4', 'רביעי'), ('5', 'חמישי'), ('6', 'שישי'), ('7', 'שביעי'), ('8', 'מפטיר'), ('H', 'הפטרה')]),
        ),
    ]
