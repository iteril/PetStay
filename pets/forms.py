from datetime import date
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import UserProfile, SitterProfile, SitterPhoto, Booking, Availability

User = get_user_model()


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(label='Email', required=True)
    role = forms.ChoiceField(
        label='Роль на сайте',
        choices=[
            (UserProfile.ROLE_OWNER, 'Я владелец питомца'),
            (UserProfile.ROLE_SITTER, 'Я исполнитель / могу взять питомца на передержку'),
        ],
        widget=forms.RadioSelect,
    )
    phone = forms.CharField(label='Телефон', required=False, max_length=30)
    city = forms.CharField(label='Город', required=False, max_length=100, initial='Москва')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'role', 'phone', 'city', 'password1', 'password2')
        labels = {'username': 'Логин'}

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = self.cleaned_data['role']
            profile.phone = self.cleaned_data.get('phone', '')
            profile.city = self.cleaned_data.get('city', '')
            profile.save()
            if profile.role == UserProfile.ROLE_SITTER:
                SitterProfile.objects.get_or_create(user=user)
        return user


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone', 'city', 'bio', 'avatar']
        labels = {
            'phone': 'Телефон',
            'city': 'Город',
            'bio': 'О себе',
            'avatar': 'Фото профиля',
        }
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }


class SitterProfileForm(forms.ModelForm):
    class Meta:
        model = SitterProfile
        fields = [
            'title', 'description', 'address', 'price_per_day', 'experience_years',
            'max_pets', 'accepts_dogs', 'accepts_cats', 'accepts_small_animals',
            'main_photo', 'is_active'
        ]
        labels = {
            'title': 'Название анкеты',
            'description': 'Описание условий передержки',
            'address': 'Адрес или район',
            'price_per_day': 'Стоимость за день, ₽',
            'experience_years': 'Опыт ухода, лет',
            'max_pets': 'Сколько питомцев могу взять одновременно',
            'accepts_dogs': 'Беру собак',
            'accepts_cats': 'Беру кошек',
            'accepts_small_animals': 'Беру мелких животных',
            'main_photo': 'Главная фотография анкеты',
            'is_active': 'Показывать анкету в общей ленте',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }


class SitterPhotoForm(forms.ModelForm):
    class Meta:
        model = SitterPhoto
        fields = ['image', 'caption']
        labels = {'image': 'Дополнительная фотография', 'caption': 'Подпись'}


class AvailabilityForm(forms.ModelForm):
    class Meta:
        model = Availability
        fields = ['date', 'note']
        labels = {'date': 'Дата', 'note': 'Комментарий'}
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_date(self):
        selected = self.cleaned_data['date']
        if selected < date.today():
            raise ValidationError('Нельзя добавить дату в прошлом.')
        return selected


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['pet_name', 'pet_type', 'contact_phone', 'comment']
        labels = {
            'pet_name': 'Имя питомца',
            'pet_type': 'Вид питомца',
            'contact_phone': 'Телефон для связи',
            'comment': 'Комментарий для исполнителя',
        }
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4}),
        }
