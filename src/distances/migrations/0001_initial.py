# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('text', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Distance',
            fields=[
                ('id', models.AutoField(auto_created=True, verbose_name='ID', primary_key=True, serialize=False)),
                ('distance', models.FloatField()),
                ('verse1', models.ForeignKey(to='text.Verse')),
                ('verse2', models.ForeignKey(to='text.Verse')),
            ],
            options={
            },
            bases=(models.Model,),
        ),
        migrations.AlterUniqueTogether(
            name='distance',
            unique_together=set([('verse1', 'verse2')]),
        ),
    ]
