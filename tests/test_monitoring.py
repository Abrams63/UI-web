import pytest
from backend.main import app
from fastapi.testclient import TestClient

# Используем TestClient для запуска приложения и инициализации сервиса мониторинга
client = TestClient(app)

def get_monitoring_service():
    """Вспомогательная функция для получения экземпляра сервиса мониторинга"""
    # Инициализируем сервис мониторинга при первом обращении
    if app.state.monitoring_service is None:
        from backend.monitoring import MonitoringService
        app.state.monitoring_service = MonitoringService()
    return app.state.monitoring_service

def test_monitoring_service_exists():
    """Тестирование существования сервиса мониторинга"""
    # Запускаем клиент для инициализации приложения
    client.get("/")
    assert app.state.monitoring_service is not None

def test_monitoring_service_methods():
    """Тестирование методов сервиса мониторинга"""
    # Запускаем клиент для инициализации приложения
    client.get("/")
    monitoring_service = app.state.monitoring_service
    
    # Проверяем наличие основных методов
    assert hasattr(monitoring_service, 'get_health_check')
    assert hasattr(monitoring_service, 'get_system_metrics')
    assert hasattr(monitoring_service, 'get_request_metrics')
    assert hasattr(monitoring_service, 'get_metrics_summary')
    
    # Проверяем, что методы вызываемые
    assert callable(getattr(monitoring_service, 'get_health_check', None))
    assert callable(getattr(monitoring_service, 'get_system_metrics', None))
    assert callable(getattr(monitoring_service, 'get_request_metrics', None))
    assert callable(getattr(monitoring_service, 'get_metrics_summary', None))

def test_health_check_method():
    """Тестирование метода проверки работоспособности"""
    # Запускаем клиент для инициализации приложения
    client.get("/")
    monitoring_service = app.state.monitoring_service
    
    health_data = monitoring_service.get_health_check()
    
    assert hasattr(health_data, 'status')
    assert health_data.status in ["healthy", "degraded"]

def test_system_metrics_method():
    """Тестирование метода получения системных метрик"""
    # Запускаем клиент для инициализации приложения
    client.get("/")
    monitoring_service = app.state.monitoring_service
    
    metrics_data = monitoring_service.get_system_metrics()
    
    assert isinstance(metrics_data, dict)
    assert "current_metrics" in metrics_data
    assert "history" in metrics_data

def test_monitoring_middleware_exists():
    """Тестирование существования промежуточного ПО мониторинга"""
    from backend.monitoring import MonitoringMiddleware
    assert MonitoringMiddleware is not None