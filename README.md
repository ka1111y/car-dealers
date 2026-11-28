\# Сеть автомобильных салонов — Car Dealers API



REST API для управления сетью автомобильных салонов. Проект разработан на Python с использованием Django REST Framework и PostgreSQL. Для передачи событий о действиях с автомобилями используется RabbitMQ.



\## Технологии



\- Python 3.14

\- Django 6.1.2

\- Django REST Framework 3.18.3

\- PostgreSQL

\- RabbitMQ

\- Docker

\- Pika

\- drf-spectacular (Swagger / OpenAPI)



\## Функциональность



\- Получение списка автомобилей и дилеров.

\- Получение отдельного автомобиля или дилера по ID.

\- Добавление, изменение и удаление автомобилей.

\- Добавление, изменение и удаление дилеров.

\- Проверка входных данных и обработка ошибок API.

\- Работа с PostgreSQL через Django ORM и Repository Pattern.

\- Публикация событий CREATE, UPDATE и DELETE в RabbitMQ при изменении автомобилей.

\- Использование паттерна Decorator для добавления публикации событий без изменения исходного CarRepository.



\## Требования



Для запуска проекта необходимы:



\- Python 3.11 или новее.

\- PostgreSQL.

\- Docker Desktop с работающим Docker Engine.

\- Git (для клонирования репозитория).



\## Установка и запуск



\### 1. Клонирование репозитория



```powershell

git clone https://github.com/ka1111y/car-dealers.git

cd car-dealers

```



\### 2. Создание виртуального окружения



```powershell

python -m venv .venv

```



Активация:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



\### 3. Установка зависимостей



```powershell

python -m pip install -r requirements.txt

```



\### 4. Настройка PostgreSQL



Создайте пользователя и базу данных PostgreSQL. Например, через SQL-консоль PostgreSQL:



```sql

CREATE USER car\_dealers\_user WITH PASSWORD 'your\_password';

CREATE DATABASE car\_dealers OWNER car\_dealers\_user;

```



Вместо `your\_password` задайте собственный пароль.



\### 5. Настройка переменных окружения



Создайте файл `.env` в корневой папке проекта на основе `.env.example`.



Пример содержимого:



```dotenv

DJANGO\_SECRET\_KEY=your-secret-key

DJANGO\_DEBUG=True



DB\_NAME=car\_dealers

DB\_USER=car\_dealers\_user

DB\_PASSWORD=your\_password

DB\_HOST=localhost

DB\_PORT=5432



RABBITMQ\_HOST=localhost

RABBITMQ\_PORT=5672

RABBITMQ\_USERNAME=guest

RABBITMQ\_PASSWORD=guest

```



Для генерации Django SECRET\_KEY можно выполнить:



```powershell

python -c "from django.core.management.utils import get\_random\_secret\_key; print(get\_random\_secret\_key())"

```



Сгенерированное значение необходимо указать вместо `your-secret-key`.



\*\*Важно:\*\* файл `.env` содержит локальные настройки и секреты. Он исключён из Git и не должен публиковаться.



\### 6. Применение миграций



```powershell

python manage.py migrate

```



\### 7. Импорт исходных данных



Импорт автомобилей:



```powershell

python manage.py import\_cars

```



Импорт дилеров:



```powershell

python manage.py import\_dealers

```



Исходные JSON-файлы находятся в папке `data/`.



\### 8. Запуск RabbitMQ



Запустите RabbitMQ с веб-интерфейсом:



```powershell

docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management

```



Веб-интерфейс RabbitMQ Management:



http://localhost:15672



Стандартные локальные учётные данные:



\- Login: `guest`

\- Password: `guest`



Эти учётные данные предназначены для локального учебного запуска.



Если контейнер уже создан ранее, вместо повторного `docker run` используйте:



```powershell

docker start rabbitmq

```



\### 9. Создание администратора Django



```powershell

python manage.py createsuperuser

```



Следуйте инструкциям в терминале.



\### 10. Запуск Django



```powershell

python manage.py runserver

```



\## API и документация



После запуска приложения доступны:



| Раздел | URL |

|---|---|

| Список автомобилей | http://127.0.0.1:8000/api/cars/ |

| Отдельный автомобиль | http://127.0.0.1:8000/api/cars/{id}/ |

| Список дилеров | http://127.0.0.1:8000/api/dealers/ |

| Отдельный дилер | http://127.0.0.1:8000/api/dealers/{id}/ |

| Swagger UI | http://127.0.0.1:8000/api/docs/ |

| OpenAPI Schema | http://127.0.0.1:8000/api/schema/ |

| Django Admin | http://127.0.0.1:8000/admin/ |



В Swagger UI можно выполнять GET, POST, PUT и DELETE запросы.



\## RabbitMQ и события



При успешном добавлении, изменении или удалении автомобиля публикуется соответствующее событие:



\- `CREATE` — создание автомобиля.

\- `UPDATE` — изменение автомобиля.

\- `DELETE` — удаление автомобиля.



Используются:



\- Exchange: `cars\_events\_exchange`

\- Queue: `cars\_events\_queue`

\- Routing Key: `cars.events`

\- Формат сообщений: JSON



Пример сообщения:



```json

{

&#x20; "eventType": "CREATE",

&#x20; "car": {

&#x20;   "id": 68,

&#x20;   "firm": "Toyota",

&#x20;   "model": "Example",

&#x20;   "year": 2024,

&#x20;   "power": 150,

&#x20;   "color": "Белый",

&#x20;   "price": "2500000.00",

&#x20;   "dealer": 34

&#x20; }

}

```



Проверить публикацию сообщений можно через веб-интерфейс RabbitMQ Management, открыв раздел Queues and Streams и выбрав `cars\_events\_queue`.



\## Проверка проекта



Запуск автоматических тестов:



```powershell

python manage.py test salon

```



Проверка конфигурации Django:



```powershell

python manage.py check

```



\## Структура проекта



```text

car-dealers/

│

├── config/                  # Настройки Django и URL-маршруты

│

├── data/                    # Исходные JSON-данные

│   ├── cars.json

│   └── dilers.json

│

├── salon/                   # Основное приложение

│   ├── management/          # Команды импорта данных

│   ├── migrations/          # Миграции БД

│   ├── models.py             # Модели данных

│   ├── serializers.py        # Сериализаторы и валидация

│   ├── views.py              # API-контроллеры

│   ├── repositories.py       # Репозитории

│   ├── events.py              # Публикация событий RabbitMQ

│   ├── event\_repository.py  # Декоратор репозитория

│   ├── repository\_factory.py # Фабрика репозитория

│   └── tests.py              # Автоматические тесты

│

├── .env.example              # Образец переменных окружения

├── .gitignore

├── manage.py

└── requirements.txt

```



\## Репозиторий



Исходный код проекта: https://github.com/ka1111y/car-dealers

