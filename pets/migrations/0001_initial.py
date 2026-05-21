# Generated manually for the PetStay course project.

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='UserProfile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('role', models.CharField(choices=[('owner', 'Владелец питомца'), ('sitter', 'Исполнитель / передержка'), ('admin', 'Администратор')], default='owner', max_length=20)),
                ('phone', models.CharField(blank=True, max_length=30)),
                ('city', models.CharField(blank=True, default='Москва', max_length=100)),
                ('bio', models.TextField(blank=True)),
                ('avatar', models.ImageField(blank=True, null=True, upload_to='avatars/')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='pet_profile', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Профиль пользователя',
                'verbose_name_plural': 'Профили пользователей',
            },
        ),
        migrations.CreateModel(
            name='SitterProfile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(default='Передержка домашних животных', max_length=160)),
                ('description', models.TextField(default='Опишите условия передержки, опыт ухода за питомцами и особенности размещения.')),
                ('address', models.CharField(blank=True, max_length=200)),
                ('price_per_day', models.PositiveIntegerField(default=800)),
                ('experience_years', models.PositiveIntegerField(default=1)),
                ('max_pets', models.PositiveIntegerField(default=1)),
                ('accepts_dogs', models.BooleanField(default=True)),
                ('accepts_cats', models.BooleanField(default=True)),
                ('accepts_small_animals', models.BooleanField(default=False)),
                ('main_photo', models.ImageField(blank=True, null=True, upload_to='sitters/main/')),
                ('is_active', models.BooleanField(default=True)),
                ('rating', models.DecimalField(decimal_places=1, default=5.0, max_digits=3)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='sitter_profile', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Анкета исполнителя',
                'verbose_name_plural': 'Анкеты исполнителей',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='Availability',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('date', models.DateField()),
                ('is_available', models.BooleanField(default=True)),
                ('note', models.CharField(blank=True, max_length=160)),
                ('sitter', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='availability_dates', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Дата доступности',
                'verbose_name_plural': 'Даты доступности',
                'ordering': ['date'],
            },
        ),
        migrations.CreateModel(
            name='Booking',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('date', models.DateField()),
                ('pet_name', models.CharField(max_length=100)),
                ('pet_type', models.CharField(default='Собака', max_length=80)),
                ('contact_phone', models.CharField(blank=True, max_length=30)),
                ('comment', models.TextField(blank=True)),
                ('status', models.CharField(choices=[('pending', 'Ожидает подтверждения'), ('confirmed', 'Подтверждено'), ('cancelled', 'Отменено')], default='confirmed', max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='owner_bookings', to=settings.AUTH_USER_MODEL)),
                ('sitter', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sitter_bookings', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Бронирование',
                'verbose_name_plural': 'Бронирования',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='SitterPhoto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='sitters/gallery/')),
                ('caption', models.CharField(blank=True, max_length=120)),
                ('uploaded_at', models.DateTimeField(auto_now_add=True)),
                ('sitter', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='photos', to='pets.sitterprofile')),
            ],
            options={
                'verbose_name': 'Фотография исполнителя',
                'verbose_name_plural': 'Фотографии исполнителей',
                'ordering': ['-uploaded_at'],
            },
        ),
        migrations.AddConstraint(
            model_name='availability',
            constraint=models.UniqueConstraint(fields=('sitter', 'date'), name='unique_sitter_date_availability'),
        ),
        migrations.AddConstraint(
            model_name='booking',
            constraint=models.UniqueConstraint(condition=~Q(status='cancelled'), fields=('sitter', 'date'), name='unique_active_booking_for_sitter_date'),
        ),
    ]
