import pytest
from backend.recaptcha_service import recaptcha_service

def test_recaptcha_service_exists():
    """Тестирование существования сервиса reCAPTCHA"""
    assert recaptcha_service is not None

def test_recaptcha_verify_method_exists():
    """Проверка наличия метода проверки reCAPTCHA"""
    # Проверяем, что у сервиса есть метод verify
    assert hasattr(recaptcha_service, 'verify')
    assert callable(getattr(recaptcha_service, 'verify', None))

def test_recaptcha_service_properties():
    """Тестирование свойств сервиса reCAPTCHA"""
    # Проверяем, что сервис имеет необходимые атрибуты
    assert hasattr(recaptcha_service, 'secret_key')
    assert hasattr(recaptcha_service, 'verify_url')