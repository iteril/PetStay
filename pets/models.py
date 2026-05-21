from django.conf import settings
from django.db import models
from django.db.models import Q


class UserProfile(models.Model):
    ROLE_OWNER = 'owner'
    ROLE_SITTER = 'sitter'
    ROLE_ADMIN = 'admin'

    ROLE_CHOICES = [
        (ROLE_OWNER, 'Владелец питомца'),
        (ROLE_SITTER, 'Исполнитель / передержка'),
        (ROLE_ADMIN, 'Администратор'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pet_profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_OWNER)
    phone = models.CharField(max_length=30, blank=True)
    city = models.CharField(max_length=100, blank=True, default='Москва')
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

    def __str__(self):
        return f'{self.user.username} — {self.get_role_display()}'

    @property
    def is_sitter(self):
        return self.role == self.ROLE_SITTER


class SitterProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sitter_profile')
    title = models.CharField(max_length=160, default='Передержка домашних животных')
    description = models.TextField(default='Опишите условия передержки, опыт ухода за питомцами и особенности размещения.')
    address = models.CharField(max_length=200, blank=True)
    price_per_day = models.PositiveIntegerField(default=800)
    experience_years = models.PositiveIntegerField(default=1)
    max_pets = models.PositiveIntegerField(default=1)
    accepts_dogs = models.BooleanField(default=True)
    accepts_cats = models.BooleanField(default=True)
    accepts_small_animals = models.BooleanField(default=False)
    main_photo = models.ImageField(upload_to='sitters/main/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=5.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Анкета исполнителя'
        verbose_name_plural = 'Анкеты исполнителей'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def pet_types_text(self):
        types = []
        if self.accepts_dogs:
            types.append('собаки')
        if self.accepts_cats:
            types.append('кошки')
        if self.accepts_small_animals:
            types.append('мелкие животные')
        return ', '.join(types) if types else 'по согласованию'


class SitterPhoto(models.Model):
    sitter = models.ForeignKey(SitterProfile, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='sitters/gallery/')
    caption = models.CharField(max_length=120, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Фотография исполнителя'
        verbose_name_plural = 'Фотографии исполнителей'
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.caption or f'Фото {self.sitter_id}'


class Availability(models.Model):
    sitter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='availability_dates')
    date = models.DateField()
    is_available = models.BooleanField(default=True)
    note = models.CharField(max_length=160, blank=True)

    class Meta:
        verbose_name = 'Дата доступности'
        verbose_name_plural = 'Даты доступности'
        ordering = ['date']
        constraints = [
            models.UniqueConstraint(fields=['sitter', 'date'], name='unique_sitter_date_availability'),
        ]

    def __str__(self):
        return f'{self.sitter.username}: {self.date} ({"доступно" if self.is_available else "недоступно"})'


class Booking(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Ожидает подтверждения'),
        (STATUS_CONFIRMED, 'Подтверждено'),
        (STATUS_CANCELLED, 'Отменено'),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='owner_bookings')
    sitter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sitter_bookings')
    date = models.DateField()
    pet_name = models.CharField(max_length=100)
    pet_type = models.CharField(max_length=80, default='Собака')
    contact_phone = models.CharField(max_length=30, blank=True)
    comment = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['sitter', 'date'],
                condition=~Q(status='cancelled'),
                name='unique_active_booking_for_sitter_date',
            )
        ]

    def __str__(self):
        return f'{self.pet_name} — {self.sitter.username} — {self.date}'
