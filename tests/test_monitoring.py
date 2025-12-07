import pytest
from backend.monitoring import monitoring_service

def test_monitoring_service_exists():
    """Тестирование существования сервиса мониторинга"""
    assert monitoring_service is not None

def test_monitoring_service_methods():
    """Тестирование методов сервиса мониторинга"""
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
    health_data = monitoring_service.get_health_check()
    
    assert isinstance(health_data, dict)
    assert "status" in health_data
    assert health_data["status"] in ["healthy", "unhealthy"]

def test_system_metrics_method():
    """Тестирование метода получения системных метрик"""
    metrics_data = monitoring_service.get_system_metrics()
    
    assert isinstance(metrics_data, dict)
    assert "cpu_percent" in metrics_data
    assert "memory_percent" in metrics_data
    assert "disk_usage_percent" in metrics_data

def test_monitoring_middleware_exists():
    """Тестирование существования промежуточного ПО мониторинга"""
    from backend.monitoring import MonitoringMiddleware
    assert MonitoringMiddleware is not None