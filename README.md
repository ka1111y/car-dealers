# Car Dealers API

**REST API для управления сетью автомобильных салонов**

Учебный проект на Python и Django REST Framework с использованием PostgreSQL и RabbitMQ. Предоставляет API для работы с автомобилями и дилерами, а также обеспечивает публикацию событий при изменении данных об автомобилях.

---

## Технологический стек

| Технология | Назначение |
|---|---|
| Python 3.14 | Основной язык |
| Django 6.1.2 | Web-фреймворк |
| Django REST Framework 3.18.3 | Разработка REST API |
| PostgreSQL | Реляционная база данных |
| RabbitMQ | Брокер сообщений |
| Docker | Запуск RabbitMQ |
| Pika 1.5.0 | Взаимодействие с RabbitMQ |
| drf-spectacular 0.30.0 | Swagger / OpenAPI |

## Возможности

- Получение списков автомобилей и дилеров.
- Получение отдельных записей по идентификатору.
- Создание, изменение и удаление автомобилей и дилеров.
- Валидация входных данных и обработка ошибок API.
- Работа с базой данных через Django ORM.
- Реализация Repository Pattern.
- Публикация событий `CREATE`, `UPDATE` и `DELETE` в RabbitMQ.
- Использование Decorator Pattern для добавления публикации событий без изменения исходного `CarRepository`.

## Архитектура

Взаимодействие компонентов при работе с автомобилями:

```text
HTTP Request
     |
     v
   View
     |
     v
Repository Factory
     |
     v
EventPublishingCarRepository
     |
     +----------------------+
     |                      |
     v                      v
CarRepository        RabbitMQEventPublisher
     |                      |
     v                      v
PostgreSQL              RabbitMQ
```

Декоратор оборачивает основной репозиторий и добавляет публикацию событий после успешного выполнения операций с автомобилями. Контроллеры не зависят от RabbitMQ и работают через интерфейс репозитория.

## Установка и запуск

### 1. Клонирование репозитория

```powershell
git clone https://github.com/ka1111y/car-dealers.git
cd car-dealers
```

### 2. Создание виртуального окружения

```powershell
python -m venv .venv
```

Активация:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Установка зависимостей

```powershell
python -m pip install -r requirements.txt
```

### 4. Настройка PostgreSQL

Создайте пользователя и базу данных PostgreSQL:

```sql
CREATE USER car_dealers_user WITH PASSWORD 'your_password';
CREATE DATABASE car_dealers OWNER car_dealers_user;
```

Вместо `your_password` укажите собственный пароль.

### 5. Настройка переменных окружения

Создайте в корне проекта файл `.env` на основе `.env.example`.

Пример конфигурации:

```dotenv
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True

DB_NAME=car_dealers
DB_USER=car_dealers_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_USERNAME=guest
RABBITMQ_PASSWORD=guest
```

Сгенерировать Django SECRET_KEY можно командой:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**Важно:** `.env` содержит локальные настройки и секреты. Файл исключён из Git и не должен публиковаться.

### 6. Применение миграций

```powershell
python manage.py migrate
```

### 7. Импорт исходных данных

Импорт автомобилей:

```powershell
python manage.py import_cars
```

Импорт дилеров:

```powershell
python manage.py import_dealers
```

Исходные данные находятся в директории `data/`.

### 8. Запуск RabbitMQ

Для запуска RabbitMQ с веб-интерфейсом используйте Docker:

```powershell
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

Если контейнер уже создан:

```powershell
docker start rabbitmq
```

Веб-интерфейс RabbitMQ Management:

http://localhost:15672

Локальные учётные данные по умолчанию:

| Параметр | Значение |
|---|---|
| Login | `guest` |
| Password | `guest` |

### 9. Создание администратора

```powershell
python manage.py createsuperuser
```

Следуйте инструкциям в терминале.

### 10. Запуск приложения

```powershell
python manage.py runserver
```

## API

После запуска приложения доступны следующие эндпоинты:

| Метод | Эндпоинт | Описание |
|---|---|---|
| GET | `/api/cars/` | Получение списка автомобилей |
| GET | `/api/cars/{id}/` | Получение автомобиля |
| POST | `/api/cars/` | Создание автомобиля |
| PUT | `/api/cars/{id}/` | Изменение автомобиля |
| DELETE | `/api/cars/{id}/` | Удаление автомобиля |
| GET | `/api/dealers/` | Получение списка дилеров |
| GET | `/api/dealers/{id}/` | Получение дилера |
| POST | `/api/dealers/` | Создание дилера |
| PUT | `/api/dealers/{id}/` | Изменение дилера |
| DELETE | `/api/dealers/{id}/` | Удаление дилера |

### Документация API

| Раздел | Адрес |
|---|---|
| Swagger UI | http://127.0.0.1:8000/api/docs/ |
| OpenAPI Schema | http://127.0.0.1:8000/api/schema/ |
| Django Admin | http://127.0.0.1:8000/admin/ |

В Swagger UI можно выполнять запросы `GET`, `POST`, `PUT` и `DELETE`.

## RabbitMQ и события

При успешном создании, изменении или удалении автомобиля публикуется соответствующее событие.

| Параметр | Значение |
|---|---|
| Exchange | `cars_events_exchange` |
| Queue | `cars_events_queue` |
| Routing Key | `cars.events` |
| Тип Exchange | `direct` |
| Формат сообщения | JSON |

Поддерживаемые события:

- `CREATE` — создание автомобиля.
- `UPDATE` — изменение автомобиля.
- `DELETE` — удаление автомобиля.

Пример сообщения:

```json
{
  "eventType": "CREATE",
  "car": {
    "id": 68,
    "firm": "Toyota",
    "model": "Example",
    "year": 2024,
    "power": 150,
    "color": "Белый",
    "price": "2500000.00",
    "dealer": 34
  }
}
```

Проверить публикацию сообщений можно через RabbitMQ Management в разделе **Queues and Streams → cars_events_queue**.

## Тестирование

Запуск автоматических тестов:

```powershell
python manage.py test salon
```

Проверка конфигурации Django:

```powershell
python manage.py check
```

## Структура проекта

```text
car-dealers/
│
├── config/                      # Конфигурация Django
│   ├── settings.py              # Настройки приложения
│   ├── urls.py                  # URL-маршруты
│   ├── asgi.py
│   └── wsgi.py
│
├── data/                        # Исходные JSON-данные
│   ├── cars.json
│   └── dilers.json
│
├── salon/                       # Основное приложение
│   ├── management/
│   │   └── commands/            # Команды импорта
│   ├── migrations/              # Миграции БД
│   ├── models.py                # Модели данных
│   ├── serializers.py           # Сериализаторы и валидация
│   ├── views.py                 # API-контроллеры
│   ├── repositories.py          # Репозитории
│   ├── events.py                # Публикация событий
│   ├── event_repository.py      # Декоратор репозитория
│   ├── repository_factory.py    # Фабрика репозитория
│   └── tests.py                 # Автоматические тесты
│
├── .env.example                 # Образец переменных окружения
├── .gitignore
├── manage.py
└── requirements.txt
```

## Репозиторий

[GitHub — Car Dealers API](https://github.com/ka1111y/car-dealers)
