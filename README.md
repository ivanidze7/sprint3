# Pereval API

REST API для управления данными о горных перевалах. Разработан для Федерация спортивного туризма России (ФСТР).

##  Возможности

-  Добавление новых перевалов
-  Просмотр информации о перевале
-  Редактирование данных (только для записей со статусом "new")
-  Просмотр всех перевалов пользователя
-  Модерация записей (статусы: new, pending, accepted, rejected)

##  Требования

- Python 3.11+
- PostgreSQL 13+
- Docker 

##  Установка и запуск

### Способ 1: Docker (рекомендуется)

```bash
# Клонируйте репозиторий
git clone https://github.com/your-username/pereval-api.git
cd pereval-api

# Настройте переменные окружения
cp .env.example .env
# Отредактируйте .env файл при необходимости

# Запустите приложение
docker-compose up -d
Способ 2: Локальная установка

bash
# Установите зависимости
pip install -r requirements.txt

# Настройте переменные окружения
export FSTR_DB_HOST=localhost
export FSTR_DB_PORT=5432
export FSTR_DB_LOGIN=postgres
export FSTR_DB_PASS=password
export FSTR_DB_NAME=pereval

# Запустите приложение
python -m app.main
 Переменные окружения

Переменная	Описание	По умолчанию
FSTR_DB_HOST	Хост базы данных	localhost
FSTR_DB_PORT	Порт базы данных	5432
FSTR_DB_LOGIN	Логин БД	postgres
FSTR_DB_PASS	Пароль БД	password
FSTR_DB_NAME	Имя базы данных	pereval
 API Endpoints

POST /submitData

Добавляет информацию о новом перевале.

Тело запроса:

json
{
  "beauty_title": "пер. ",
  "title": "Пхия",
  "other_titles": "Триев",
  "connect": "",
  "add_time": "2021-09-22 13:18:13",
  "user": {
    "email": "user@example.com",
    "fam": "Пупкин",
    "name": "Василий",
    "otc": "Иванович",
    "phone": "+7 555 55 55"
  },
  "coords": {
    "latitude": "45.3842",
    "longitude": "7.1525",
    "height": "1200"
  },
  "level": {
    "winter": "",
    "summer": "1А",
    "autumn": "1А",
    "spring": ""
  },
  "images": [
    {"data": "base64_encoded_image", "title": "Седловина"}
  ]
}
Ответ:

json
{
  "status": 200,
  "message": null,
  "id": 42
}
GET /submitData/{id}

Получает информацию о перевале по ID.

Ответ:

json
{
  "id": 1,
  "date_added": "2023-10-01 12:00:00",
  "raw_data": { ... },
  "status": "new",
  "email": "user@example.com",
  ...
}
PATCH /submitData/{id}

Редактирует существующую запись (только если статус "new").

Тело запроса: аналогично POST /submitData

Ответ:

json
{
  "state": 1,
  "message": "Запись успешно обновлена"
}
GET /submitData/?user__email=email@example.com

Получает все перевалы, отправленные пользователем.

Ответ:

json
[
  {
    "id": 1,
    "date_added": "2023-10-01 12:00:00",
    "status": "new",
    "beauty_title": "пер. ",
    "title": "Пхия",
    "email": "user@example.com",
    "fam": "Пупкин",
    "name": "Василий",
    "otc": "Иванович"
  }
]
 Структура базы данных

users - информация о пользователях
pereval_added - основные данные о перевалах
coords - координаты перевалов
levels - уровни сложности по сезонам
pereval_images - изображения перевалов
 Тестирование

bash
# Запуск тестов
python -m pytest tests/ -v

# Запуск с покрытием
python -m pytest tests/ --cov=app --cov-report=html
 Статусы модерации

new - новая запись (можно редактировать)
pending - на модерации
accepted - одобрено
rejected - отклонено
 Ссылки

Документация Swagger
Альтернативная документация
 Разработка

Создайте feature-ветку: git checkout -b feature/new-feature
Внесите изменения и сделайте коммиты
Отправьте изменения: git push origin feature/new-feature
Создайте Pull Request
 Лицензия

MIT License

text

### 2. Создаем тесты `tests/test_api.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import DatabaseManager

client = TestClient(app)

def test_submit_data():
    """Тест добавления нового перевала"""
    test_data = {
        "beauty_title": "пер. ",
        "title": "Тестовый перевал",
        "other_titles": "Тест",
        "connect": "",
        "add_time": "2023-10-01 12:00:00",
        "user": {
            "email": "test@example.com",
            "fam": "Тестов",
            "name": "Иван",
            "otc": "Петрович",
            "phone": "+7 999 999 99 99"
        },
        "coords": {
            "latitude": "45.3842",
            "longitude": "7.1525",
            "height": "1200"
        },
        "level": {
            "winter": "",
            "summer": "1А",
            "autumn": "1А",
            "spring": ""
        },
        "images": []
    }
    
    response = client.post("/submitData", json=test_data)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == 200
    assert data["id"] is not None
    return data["id"]

def test_get_pereval():
    """Тест получения перевала по ID"""
    pereval_id = test_submit_data()
    response = client.get(f"/submitData/{pereval_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == pereval_id
    assert data["status"] == "new"

def test_update_pereval():
    """Тест обновления перевала"""
    pereval_id = test_submit_data()
    
    update_data = {
        "beauty_title": "пер. ",
        "title": "Обновленный перевал",
        "other_titles": "Обновление",
        "connect": "соединяет долины",
        "add_time": "2023-10-01 12:00:00",
        "user": {
            "email": "test@example.com",
            "fam": "Тестов",
            "name": "Иван",
            "otc": "Петрович",
            "phone": "+7 999 999 99 99"
        },
        "coords": {
            "latitude": "46.3842",
            "longitude": "8.1525",
            "height": "1300"
        },
        "level": {
            "winter": "1Б",
            "summer": "1А",
            "autumn": "1А",
            "spring": ""
        },
        "images": []
    }
    
    response = client.patch(f"/submitData/{pereval_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["state"] == 1

def test_get_perevals_by_email():
    """Тест получения перевалов по email"""
    test_submit_data()  # Создаем тестовые данные
    
    response = client.get("/submitData/", params={"user__email": "test@example.com"})
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

def test_health_check():
    """Тест проверки здоровья приложения"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data