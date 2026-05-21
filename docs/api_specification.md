# REST API PetStay

DRF-интерфейс доступен только администраторам и staff-пользователям. Обычные пользователи работают через HTML-страницы сайта.

| Ресурс | URL | Доступ авторизованного администратора | Доступ обычного пользователя | Назначение |
|---|---|---|---|---|
| Профили пользователей | `/api/profiles/` | CRUD | нет | Управление ролями и контактами |
| Анкеты исполнителей | `/api/sitters/` | CRUD | нет | Управление объявлениями передержки |
| Фото исполнителей | `/api/sitter-photos/` | CRUD | нет | Управление галереями |
| Доступные даты | `/api/availability/` | CRUD | нет | Управление календарём исполнителей |
| Бронирования | `/api/bookings/` | CRUD | нет | Просмотр и управление бронированиями |

## Примеры JSON

### SitterProfile
```json
{
  "id": 1,
  "title": "Домашняя передержка в уютной квартире",
  "description": "Регулярные прогулки, фотоотчёты и спокойная домашняя обстановка.",
  "address": "м. Сокол",
  "price_per_day": 800,
  "experience_years": 3,
  "max_pets": 2,
  "accepts_dogs": true,
  "accepts_cats": true,
  "accepts_small_animals": false,
  "is_active": true,
  "rating": "5.0"
}
```

### Availability
```json
{
  "id": 1,
  "sitter": 2,
  "date": "2026-06-10",
  "is_available": true,
  "note": "Могу взять собаку на один день"
}
```

### Booking
```json
{
  "id": 1,
  "owner": 4,
  "sitter": 2,
  "date": "2026-06-10",
  "pet_name": "Боня",
  "pet_type": "Собака",
  "contact_phone": "+7 900 000-00-00",
  "comment": "Нужна передержка на день",
  "status": "confirmed"
}
```
