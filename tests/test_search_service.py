import pytest
from backend.search_service import SearchService

def test_search_service_initialization():
    """Тестирование инициализации поискового сервиса"""
    search_service = SearchService()
    
    assert search_service is not None
    # Проверяем, что у сервиса есть необходимые методы
    assert hasattr(search_service, 'search')
    assert hasattr(search_service, 'add_document')
    assert hasattr(search_service, 'remove_document')

def test_search_method_exists():
    """Проверка наличия метода поиска"""
    search_service = SearchService()
    
    # Проверяем, что метод существует
    assert callable(getattr(search_service, 'search', None))

def test_add_document_method_exists():
    """Проверка наличия метода добавления документа"""
    search_service = SearchService()
    
    # Проверяем, что метод существует
    assert callable(getattr(search_service, 'add_document', None))

def test_remove_document_method_exists():
    """Проверка наличия метода удаления документа"""
    search_service = SearchService()
    
    # Проверяем, что метод существует
    assert callable(getattr(search_service, 'remove_document', None))