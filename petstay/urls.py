from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from pets.api import (
    UserProfileViewSet,
    SitterProfileViewSet,
    SitterPhotoViewSet,
    AvailabilityViewSet,
    BookingViewSet,
)

router = DefaultRouter()
router.register(r'profiles', UserProfileViewSet, basename='profiles')
router.register(r'sitters', SitterProfileViewSet, basename='sitters')
router.register(r'sitter-photos', SitterPhotoViewSet, basename='sitter-photos')
router.register(r'availability', AvailabilityViewSet, basename='availability')
router.register(r'bookings', BookingViewSet, basename='bookings')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', include('pets.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
