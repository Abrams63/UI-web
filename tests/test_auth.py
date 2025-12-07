import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.auth import get_password_hash, verify_password, authenticate_user, create_access_token, get_user, fake_users_db
from backend.auth import UserCreate, UserInDB, Role

client = TestClient(app)

def test_password_hashing():
    """Тестирование хеширования паролей"""
    password = "testpassword"
    hashed = get_password_hash(password)
    
    # Проверяем, что пароль был захеширован
    assert hashed != password
    
    # Проверяем, что хешированный пароль действительно работает
    assert verify_password(password, hashed)

def test_user_authentication():
    """Тестирование аутентификации пользователя"""
    # Создаем тестового пользователя
    username = "testuser"
    password = "testpassword"
    hashed_password = get_password_hash(password)
    
    # Добавляем пользователя в тестовую базу
    fake_users_db[username] = UserInDB(
        username=username,
        email="test@example.com",
        role=Role.USER,
        hashed_password=hashed_password
    )
    
    # Тестируем аутентификацию
    authenticated_user = authenticate_user(username, password)
    assert authenticated_user is not None
    assert authenticated_user.username == username
    
    # Тестируем неправильный пароль
    wrong_password_user = authenticate_user(username, "wrongpassword")
    assert wrong_password_user is None
    
    # Удаляем тестового пользователя
    del fake_users_db[username]

def test_get_user():
    """Тестирование получения пользователя"""
    username = "testuser2"
    password = "testpassword"
    hashed_password = get_password_hash(password)
    
    # Добавляем пользователя в тестовую базу
    fake_users_db[username] = UserInDB(
        username=username,
        email="test@example.com",
        role=Role.USER,
        hashed_password=hashed_password
    )
    
    # Получаем пользователя
    user = get_user(username)
    assert user is not None
    assert user.username == username
    
    # Проверяем несуществующего пользователя
    non_existent_user = get_user("nonexistent")
    assert non_existent_user is None
    
    # Удаляем тестового пользователя
    del fake_users_db[username]

def test_create_access_token():
    """Тестирование создания токена доступа"""
    data = {"sub": "testuser", "role": "user"}
    token = create_access_token(data)
    
    # Проверяем, что токен был создан
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0