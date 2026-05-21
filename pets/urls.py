from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('sitter/profile/edit/', views.sitter_profile_edit, name='sitter_profile_edit'),
    path('sitter/photos/upload/', views.upload_sitter_photo, name='upload_sitter_photo'),
    path('sitter/photos/<int:photo_id>/delete/', views.delete_sitter_photo, name='delete_sitter_photo'),
    path('sitter/availability/', views.manage_availability, name='manage_availability'),
    path('sitters/<int:sitter_id>/', views.sitter_detail, name='sitter_detail'),
    path('sitters/<int:sitter_id>/book/<str:selected_date>/', views.book_sitter, name='book_sitter'),
    path('booking/<int:booking_id>/success/', views.booking_success, name='booking_success'),
    path('bookings/', views.my_bookings, name='my_bookings'),
]
