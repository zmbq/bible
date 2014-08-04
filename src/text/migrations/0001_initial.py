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
                ('id', models.AutoField(primary_key=True, verbose_name='ID', auto_created=True, serialize=False)),
                ('mamre_code', models.CharField(unique=True, max_length=3)),
                ('name', models.CharField(unique=True, max_length=50)),
            ],
            options={
            },
            bases=(models.Model,),
        ),
        migrations.CreateModel(
            name='Distance',
            fields=[
                ('id', models.AutoField(primary_key=True, verbose_name='ID', auto_created=True, serialize=False)),
                ('distance', models.FloatField()),
            ],
            options={
            },
            bases=(models.Model,),
        ),
        migrations.CreateModel(
            name='Verse',
            fields=[
                ('id', models.AutoField(primary_key=True, verbose_name='ID', auto_created=True, serialize=False)),
                ('chapter', models.IntegerField()),
                ('number', models.IntegerField()),
                ('vowel_text', models.CharField(max_length=1024)),
                ('plain_text', models.CharField(max_length=1024)),
                ('book', models.ForeignKey(to='text.Book')),
            ],
            options={
            },
            bases=(models.Model,),
        ),
        migrations.AddField(
            model_name='distance',
            name='verse2',
            field=models.ForeignKey(to='text.Verse'),
            preserve_default=True,
        ),
        migrations.AddField(
            model_name='distance',
            name='verse1',
            field=models.ForeignKey(to='text.Verse'),
            preserve_default=True,
        ),
        migrations.AlterUniqueTogether(
            name='distance',
            unique_together=set([('verse1', 'verse2')]),
        ),
        migrations.AlterUniqueTogether(
            name='verse',
            unique_together=set([('book', 'chapter', 'number')]),
        ),
    ]
