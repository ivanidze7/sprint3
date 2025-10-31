import pytest
from app.database import DatabaseManager


def test_database_connection():
    """Тест подключения к базе данных"""
    db = DatabaseManager()
    conn = db.get_connection()
    assert conn is not None
    conn.close()


def test_validate_data():
    """Тест валидации данных"""
    db = DatabaseManager()

    valid_data = {
        "beauty_title": "пер. ",
        "title": "Тестовый",
        "add_time": "2023-10-01",
        "user": {
            "email": "test@test.com",
            "fam": "Test",
            "name": "Test",
            "phone": "123"
        },
        "coords": {
            "latitude": "45.0",
            "longitude": "45.0",
            "height": "1000"
        },
        "level": {}
    }

    assert db.validate_data(valid_data) == True

    # Тест с неполными данными
    invalid_data = valid_data.copy()
    del invalid_data["user"]["email"]
    assert db.validate_data(invalid_data) == False