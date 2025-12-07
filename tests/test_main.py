import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_root_endpoint():
    """Тестирование корневого эндпоинта"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")

def test_health_check():
    """Тестирование эндпоинта проверки работоспособности"""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"

def test_system_metrics():
    """Тестирование эндпоинта системной метрики"""
    response = client.get("/metrics/system")
    assert response.status_code == 200
    
    data = response.json()
    # Проверяем наличие основных метрик
    assert "cpu_percent" in data
    assert "memory_percent" in data
    assert "disk_usage_percent" in data

def test_request_metrics():
    """Тестирование эндпоинта метрики запросов"""
    response = client.get("/metrics/requests")
    assert response.status_code == 200
    
    data = response.json()
    # Проверяем наличие счетчиков запросов
    assert "total_requests" in data
    assert "requests_by_endpoint" in data

def test_metrics_summary():
    """Тестирование эндпоинта обобщенной метрики"""
    response = client.get("/metrics")
    assert response.status_code == 200
    
    data = response.json()
    # Проверяем наличие обобщенных метрик
    assert "system_metrics" in data
    assert "request_metrics" in data

def test_static_file_serving():
    """Тестирование обслуживания статических файлов"""
    # Проверяем, что index.html доступен по прямому пути
    response = client.get("/index.html")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")

def test_404_error():
    """Тестирование ошибки 404 для несуществующих файлов"""
    response = client.get("/nonexistent/file.html")
    assert response.status_code == 404
    assert "detail" in response.json()
    assert response.json()["detail"] == "File not found"