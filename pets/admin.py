from django.contrib import admin
from .models import UserProfile, SitterProfile, SitterPhoto, Availability, Booking


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone', 'city', 'created_at')
    list_filter = ('role', 'city')
    search_fields = ('user__username', 'user__email', 'phone', 'city')


class SitterPhotoInline(admin.TabularInline):
    model = SitterPhoto
    extra = 1


@admin.register(SitterProfile)
class SitterProfileAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'price_per_day', 'rating', 'is_active', 'updated_at')
    list_filter = ('is_active', 'accepts_dogs', 'accepts_cats', 'accepts_small_animals')
    search_fields = ('title', 'user__username', 'description', 'address')
    inlines = [SitterPhotoInline]


@admin.register(SitterPhoto)
class SitterPhotoAdmin(admin.ModelAdmin):
    list_display = ('sitter', 'caption', 'uploaded_at')
    search_fields = ('caption', 'sitter__title')


@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ('sitter', 'date', 'is_available', 'note')
    list_filter = ('is_available', 'date')
    search_fields = ('sitter__username', 'note')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('pet_name', 'pet_type', 'owner', 'sitter', 'date', 'status', 'created_at')
    list_filter = ('status', 'date', 'pet_type')
    search_fields = ('pet_name', 'owner__username', 'sitter__username', 'contact_phone')
