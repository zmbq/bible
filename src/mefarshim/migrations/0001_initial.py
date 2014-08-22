# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('text', '0002_verse_cantillation_text'),
    ]

    operations = [
        migrations.CreateModel(
            name='Mefaresh',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, verbose_name='ID', serialize=False)),
                ('name', models.CharField(unique=True, max_length=40)),
                ('order', models.IntegerField(unique=True)),
            ],
            options={
            },
            bases=(models.Model,),
        ),
        migrations.CreateModel(
            name='Perush',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, verbose_name='ID', serialize=False)),
                ('perush', models.TextField()),
                ('mefaresh', models.ForeignKey(to='mefarshim.Mefaresh')),
                ('verse', models.ForeignKey(to='text.Verse')),
            ],
            options={
            },
            bases=(models.Model,),
        ),
        migrations.AlterUniqueTogether(
            name='perush',
            unique_together=set([('mefaresh', 'verse')]),
        ),
    ]
