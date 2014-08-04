# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Book',
            fields=[
                ('id', models.AutoField(auto_created=True, verbose_name='ID', primary_key=True, serialize=False)),
                ('mamre_code', models.CharField(unique=True, max_length=3)),
                ('name', models.CharField(unique=True, max_length=50)),
            ],
            options={
            },
            bases=(models.Model,),
        ),
        migrations.CreateModel(
            name='Verse',
            fields=[
                ('id', models.AutoField(auto_created=True, verbose_name='ID', primary_key=True, serialize=False)),
                ('chapter', models.IntegerField()),
                ('number', models.IntegerField()),
                ('type', models.CharField(choices=[('P', 'Plain'), ('V', 'Vowels'), ('C', 'Cantellion')], max_length=3)),
                ('text', models.CharField(max_length=1024)),
                ('book', models.ForeignKey(to='text.Book')),
            ],
            options={
            },
            bases=(models.Model,),
        ),
        migrations.AlterUniqueTogether(
            name='verse',
            unique_together=set([('book', 'chapter', 'number', 'type')]),
        ),
    ]
