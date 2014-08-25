# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('text', '0002_verse_cantillation_text'),
    ]

    operations = [
        migrations.CreateModel(
            name='Parasha',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True, verbose_name='ID', auto_created=True)),
                ('name', models.CharField(max_length=40, unique=True)),
                ('pairing', models.IntegerField()),
                ('book', models.ForeignKey(to='text.Book')),
            ],
            options={
            },
            bases=(models.Model,),
        ),
        migrations.CreateModel(
            name='ParashaSection',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True, verbose_name='ID', auto_created=True)),
                ('section', models.CharField(max_length=1, choices=[('1', 'ראשון'), ('2', 'שני'), ('3', 'שלישי'), ('4', 'רביעי'), ('5', 'חמישי'), ('6', 'שישי'), ('7', 'שביעי'), ('8', 'מפטיר'), ('N', 'הפטרה')])),
                ('first_verse', models.ForeignKey(to='text.Verse')),
                ('last_verse', models.ForeignKey(to='text.Verse')),
                ('parasha', models.ForeignKey(to='text.Parasha')),
            ],
            options={
            },
            bases=(models.Model,),
        ),
    ]
