from datetime import date, timedelta
import calendar

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.dateparse import parse_date

from .forms import (
    RegistrationForm,
    UserProfileForm,
    SitterProfileForm,
    SitterPhotoForm,
    AvailabilityForm,
    BookingForm,
)
from .models import UserProfile, SitterProfile, SitterPhoto, Availability, Booking


def _get_pet_profile(user):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile


def _calendar_days_for_sitter(sitter_user, year=None, month=None):
    today = date.today()
    year = year or today.year
    month = month or today.month

    first_day = date(year, month, 1)
    _, days_in_month = calendar.monthrange(year, month)
    month_days = [date(year, month, day) for day in range(1, days_in_month + 1)]

    start = month_days[0]
    end = month_days[-1]
    availability = {
        item.date: item for item in Availability.objects.filter(
            sitter=sitter_user,
            date__range=(start, end),
            is_available=True,
        )
    }
    booked = set(
        Booking.objects.filter(
            sitter=sitter_user,
            date__range=(start, end),
        ).exclude(status=Booking.STATUS_CANCELLED).values_list('date', flat=True)
    )

    prefix_blanks = first_day.weekday()
    days = [None] * prefix_blanks
    for day in month_days:
        is_past = day < today
        is_available = day in availability and not is_past
        is_booked = day in booked
        days.append({
            'date': day,
            'number': day.day,
            'is_available': is_available and not is_booked,
            'is_booked': is_booked,
            'is_past': is_past,
            'note': availability.get(day).note if day in availability else '',
        })
    while len(days) % 7 != 0:
        days.append(None)

    previous_month = first_day - timedelta(days=1)
    next_month = (date(year, month, days_in_month) + timedelta(days=1))
    return {
        'month_label': first_day.strftime('%B %Y'),
        'year': year,
        'month': month,
        'days': days,
        'weeks': [days[i:i + 7] for i in range(0, len(days), 7)],
        'prev_year': previous_month.year,
        'prev_month': previous_month.month,
        'next_year': next_month.year,
        'next_month': next_month.month,
        'weekdays': ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'],
    }


def home(request):
    sitters = (
        SitterProfile.objects
        .select_related('user', 'user__pet_profile')
        .filter(is_active=True, user__pet_profile__role=UserProfile.ROLE_SITTER)
        .order_by('-rating', '-created_at')
    )
    return render(request, 'pets/home.html', {'sitters': sitters})


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация выполнена. Профиль создан.')
            if _get_pet_profile(user).role == UserProfile.ROLE_SITTER:
                return redirect('sitter_profile_edit')
            return redirect('home')
    else:
        form = RegistrationForm()
    return render(request, 'pets/register.html', {'form': form})


@login_required
def dashboard(request):
    profile = _get_pet_profile(request.user)
    if request.user.is_staff and profile.role != UserProfile.ROLE_ADMIN:
        profile.role = UserProfile.ROLE_ADMIN
        profile.save(update_fields=['role'])

    owner_bookings = Booking.objects.filter(owner=request.user).select_related('sitter', 'sitter__sitter_profile')[:5]
    sitter_bookings = Booking.objects.filter(sitter=request.user).select_related('owner')[:5]
    return render(request, 'pets/dashboard.html', {
        'profile': profile,
        'owner_bookings': owner_bookings,
        'sitter_bookings': sitter_bookings,
    })


@login_required
def profile_edit(request):
    profile = _get_pet_profile(request.user)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлён.')
            return redirect('dashboard')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'pets/profile_edit.html', {'form': form})


@login_required
def sitter_profile_edit(request):
    profile = _get_pet_profile(request.user)
    if profile.role != UserProfile.ROLE_SITTER and not request.user.is_staff:
        messages.error(request, 'Редактировать анкету передержки может только исполнитель.')
        return redirect('dashboard')

    if profile.role != UserProfile.ROLE_SITTER:
        profile.role = UserProfile.ROLE_SITTER
        profile.save(update_fields=['role'])

    sitter, _ = SitterProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = SitterProfileForm(request.POST, request.FILES, instance=sitter)
        if form.is_valid():
            form.save()
            messages.success(request, 'Анкета исполнителя сохранена.')
            return redirect('sitter_profile_edit')
    else:
        form = SitterProfileForm(instance=sitter)

    photo_form = SitterPhotoForm()
    return render(request, 'pets/sitter_profile_edit.html', {
        'form': form,
        'photo_form': photo_form,
        'sitter': sitter,
    })


@login_required
def upload_sitter_photo(request):
    profile = _get_pet_profile(request.user)
    if profile.role != UserProfile.ROLE_SITTER:
        messages.error(request, 'Загружать фото в анкету может только исполнитель.')
        return redirect('dashboard')
    sitter, _ = SitterProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = SitterPhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.sitter = sitter
            photo.save()
            messages.success(request, 'Фотография добавлена.')
    return redirect('sitter_profile_edit')


@login_required
def delete_sitter_photo(request, photo_id):
    photo = get_object_or_404(SitterPhoto, id=photo_id, sitter__user=request.user)
    if request.method == 'POST':
        photo.delete()
        messages.success(request, 'Фотография удалена.')
    return redirect('sitter_profile_edit')


@login_required
def manage_availability(request):
    profile = _get_pet_profile(request.user)
    if profile.role != UserProfile.ROLE_SITTER:
        messages.error(request, 'Календарь доступности есть только у исполнителей.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = AvailabilityForm(request.POST)
        action = request.POST.get('action')
        if form.is_valid():
            selected_date = form.cleaned_data['date']
            note = form.cleaned_data.get('note', '')
            if action == 'remove':
                Availability.objects.filter(sitter=request.user, date=selected_date).delete()
                messages.success(request, 'Дата удалена из календаря доступности.')
            else:
                Availability.objects.update_or_create(
                    sitter=request.user,
                    date=selected_date,
                    defaults={'is_available': True, 'note': note},
                )
                messages.success(request, 'Дата добавлена в календарь доступности.')
            return redirect('manage_availability')
    else:
        form = AvailabilityForm()

    today = date.today()
    calendar_context = _calendar_days_for_sitter(request.user, today.year, today.month)
    availability = Availability.objects.filter(sitter=request.user, date__gte=today).order_by('date')[:60]
    return render(request, 'pets/manage_availability.html', {
        'form': form,
        'calendar': calendar_context,
        'availability': availability,
    })


def sitter_detail(request, sitter_id):
    sitter = get_object_or_404(
        SitterProfile.objects.select_related('user', 'user__pet_profile').prefetch_related('photos'),
        id=sitter_id,
        is_active=True,
    )
    today = date.today()
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))
    calendar_context = _calendar_days_for_sitter(sitter.user, year, month)
    return render(request, 'pets/sitter_detail.html', {
        'sitter': sitter,
        'calendar': calendar_context,
    })


@login_required
def book_sitter(request, sitter_id, selected_date):
    sitter = get_object_or_404(SitterProfile.objects.select_related('user'), id=sitter_id, is_active=True)
    booking_date = parse_date(selected_date)
    if not booking_date:
        messages.error(request, 'Дата бронирования указана некорректно.')
        return redirect('sitter_detail', sitter_id=sitter.id)

    if booking_date < date.today():
        messages.error(request, 'Нельзя забронировать дату в прошлом.')
        return redirect('sitter_detail', sitter_id=sitter.id)

    is_available = Availability.objects.filter(sitter=sitter.user, date=booking_date, is_available=True).exists()
    is_booked = Booking.objects.filter(sitter=sitter.user, date=booking_date).exclude(status=Booking.STATUS_CANCELLED).exists()
    if not is_available or is_booked:
        messages.error(request, 'Эта дата уже недоступна для бронирования.')
        return redirect('sitter_detail', sitter_id=sitter.id)

    initial_phone = ''
    if hasattr(request.user, 'pet_profile'):
        initial_phone = request.user.pet_profile.phone

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.owner = request.user
            booking.sitter = sitter.user
            booking.date = booking_date
            booking.status = Booking.STATUS_CONFIRMED
            try:
                booking.save()
            except IntegrityError:
                messages.error(request, 'Дата уже занята другим бронированием.')
                return redirect('sitter_detail', sitter_id=sitter.id)
            Availability.objects.filter(sitter=sitter.user, date=booking_date).update(is_available=False)
            return redirect('booking_success', booking_id=booking.id)
    else:
        form = BookingForm(initial={'contact_phone': initial_phone})

    return render(request, 'pets/book_sitter.html', {
        'sitter': sitter,
        'booking_date': booking_date,
        'form': form,
    })


@login_required
def booking_success(request, booking_id):
    booking = get_object_or_404(Booking.objects.select_related('sitter', 'sitter__sitter_profile'), id=booking_id, owner=request.user)
    return render(request, 'pets/booking_success.html', {'booking': booking})


@login_required
def my_bookings(request):
    profile = _get_pet_profile(request.user)
    owner_bookings = Booking.objects.filter(owner=request.user).select_related('sitter', 'sitter__sitter_profile')
    sitter_bookings = Booking.objects.filter(sitter=request.user).select_related('owner') if profile.role == UserProfile.ROLE_SITTER else []
    return render(request, 'pets/my_bookings.html', {
        'profile': profile,
        'owner_bookings': owner_bookings,
        'sitter_bookings': sitter_bookings,
    })
