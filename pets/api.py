from rest_framework import viewsets
from .models import UserProfile, SitterProfile, SitterPhoto, Availability, Booking
from .permissions import IsAdminOrStaff
from .serializers import (
    UserProfileSerializer,
    SitterProfileSerializer,
    SitterPhotoSerializer,
    AvailabilitySerializer,
    BookingSerializer,
)


class AdminOnlyMixin:
    permission_classes = [IsAdminOrStaff]


class UserProfileViewSet(AdminOnlyMixin, viewsets.ModelViewSet):
    queryset = UserProfile.objects.select_related('user').all()
    serializer_class = UserProfileSerializer


class SitterProfileViewSet(AdminOnlyMixin, viewsets.ModelViewSet):
    queryset = SitterProfile.objects.select_related('user').prefetch_related('photos').all()
    serializer_class = SitterProfileSerializer


class SitterPhotoViewSet(AdminOnlyMixin, viewsets.ModelViewSet):
    queryset = SitterPhoto.objects.select_related('sitter').all()
    serializer_class = SitterPhotoSerializer


class AvailabilityViewSet(AdminOnlyMixin, viewsets.ModelViewSet):
    queryset = Availability.objects.select_related('sitter').all()
    serializer_class = AvailabilitySerializer


class BookingViewSet(AdminOnlyMixin, viewsets.ModelViewSet):
    queryset = Booking.objects.select_related('owner', 'sitter').all()
    serializer_class = BookingSerializer
