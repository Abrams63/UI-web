import pytest
from backend.email_service import EmailService, EmailData

def test_email_data_model():
    """Тестирование модели данных электронной почты"""
    email_data = EmailData(
        to="test@example.com",
        subject="Test Subject",
        body="Test Body"
    )
    
    assert email_data.to == "test@example.com"
    assert email_data.subject == "Test Subject"
    assert email_data.body == "Test Body"

def test_email_service_initialization():
    """Тестирование инициализации сервиса электронной почты"""
    email_service = EmailService()
    
    assert email_service is not None
    # Проверяем, что у сервиса есть необходимые методы
    assert hasattr(email_service, 'send_email')
    assert hasattr(email_service, 'send_welcome_email')
    assert hasattr(email_service, 'send_notification_email')

# Заглушка для теста отправки электронной почты, 
# так как реальная отправка может не работать в тестовой среде
def test_email_service_send_email_method_exists():
    """Проверка наличия метода отправки электронной почты"""
    email_service = EmailService()
    
    # Проверяем, что метод существует
    assert callable(getattr(email_service, 'send_email', None))