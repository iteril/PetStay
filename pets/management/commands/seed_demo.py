from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from pets.models import UserProfile, SitterProfile, Availability


class Command(BaseCommand):
    help = 'Creates demo sitter accounts, profiles and availability dates.'

    def handle(self, *args, **options):
        User = get_user_model()
        demo_data = [
            {
                'username': 'sitter_anna',
                'email': 'anna@example.com',
                'city': 'Москва',
                'title': 'Домашняя передержка в уютной квартире',
                'description': 'Беру собак и кошек. Регулярные прогулки, фотоотчёты и спокойная домашняя обстановка.',
                'address': 'м. Сокол',
                'price_per_day': 800,
                'rating': 5.0,
            },
            {
                'username': 'sitter_maria',
                'email': 'maria@example.com',
                'city': 'Москва',
                'title': 'Передержка рядом с частным домом',
                'description': 'Подходит для активных собак. Есть прогулки в парке, опыт ухода за щенками и пожилыми питомцами.',
                'address': 'Химки',
                'price_per_day': 1100,
                'rating': 4.8,
            },
            {
                'username': 'sitter_ivan',
                'email': 'ivan@example.com',
                'city': 'Москва',
                'title': 'Забота о кошках с наблюдением',
                'description': 'Спокойная передержка для кошек и мелких животных. Чистая отдельная комната, ежедневная связь с владельцем.',
                'address': 'м. Белорусская',
                'price_per_day': 650,
                'rating': 4.9,
            },
        ]

        for idx, item in enumerate(demo_data):
            user, created = User.objects.get_or_create(
                username=item['username'],
                defaults={'email': item['email']},
            )
            if created:
                user.set_password('demo12345')
                user.save()

            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = UserProfile.ROLE_SITTER
            profile.city = item['city']
            profile.phone = '+7 900 000-00-0' + str(idx)
            profile.bio = 'Демонстрационный исполнитель для проверки курсового проекта.'
            profile.save()

            sitter, _ = SitterProfile.objects.get_or_create(user=user)
            sitter.title = item['title']
            sitter.description = item['description']
            sitter.address = item['address']
            sitter.price_per_day = item['price_per_day']
            sitter.rating = item['rating']
            sitter.is_active = True
            sitter.save()

            for offset in [idx + 1, idx + 3, idx + 6, idx + 9, idx + 13]:
                Availability.objects.update_or_create(
                    sitter=user,
                    date=date.today() + timedelta(days=offset),
                    defaults={'is_available': True, 'note': 'Доступно для бронирования'},
                )

        self.stdout.write(self.style.SUCCESS('Demo data created. Demo password for sitters: demo12345'))
