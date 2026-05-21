from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import UserProfile, SitterProfile, SitterPhoto, Availability, Booking

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'is_staff', 'is_superuser']


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = ['id', 'user', 'role', 'phone', 'city', 'bio', 'avatar', 'created_at']


class SitterPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = SitterPhoto
        fields = ['id', 'sitter', 'image', 'caption', 'uploaded_at']


class SitterProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    photos = SitterPhotoSerializer(many=True, read_only=True)

    class Meta:
        model = SitterProfile
        fields = [
            'id', 'user', 'title', 'description', 'address', 'price_per_day',
            'experience_years', 'max_pets', 'accepts_dogs', 'accepts_cats',
            'accepts_small_animals', 'main_photo', 'photos', 'is_active',
            'rating', 'created_at', 'updated_at'
        ]


class AvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Availability
        fields = ['id', 'sitter', 'date', 'is_available', 'note']


class BookingSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    sitter_username = serializers.CharField(source='sitter.username', read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'owner', 'owner_username', 'sitter', 'sitter_username',
            'date', 'pet_name', 'pet_type', 'contact_phone', 'comment',
            'status', 'created_at'
        ]
