from datetime import timedelta
from fastapi import FastAPI, Depends, HTTPException, status, Form, File, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel
from typing import Optional
import os

from backend.auth import (
    Role, Token, User, UserInDB, UserCreate, UserLogin,
    fake_users_db, authenticate_user, create_access_token,
    get_current_user, require_role, get_password_hash, get_user
)
from backend.oauth2 import router as oauth2_router
from backend.email_service import EmailService, EmailData
from backend.search_service import SearchService
from backend.recaptcha_service import recaptcha_service
from backend.monitoring import MonitoringService, MonitoringMiddleware
# Initialize monitoring_service as None to avoid asyncio issues during import
monitoring_service = None

# Create FastAPI app with monitoring middleware
app = FastAPI(title="Secure API with JWT Auth and RBAC", version="1.0.0")

# Add monitoring middleware
app.add_middleware(MonitoringMiddleware)

# Инициализируем сервис мониторинга при создании приложения
from backend.monitoring import MonitoringService
monitoring_service = MonitoringService(auto_start_metrics_collection=True)
app.state.monitoring_service = monitoring_service

# Initialize monitoring service on startup
@app.on_event("startup")
async def startup_event():
    global monitoring_service
    # Убедимся, что сервис мониторинга запущен
    monitoring_service = app.state.monitoring_service

# Include OAuth2 routes
app.include_router(oauth2_router)

# Email service
email_service = EmailService()

# Search service
search_service = SearchService()

# Mount static files (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="."), name="static")

# Monitoring endpoints
@app.get("/health")
async def health_check():
    return monitoring_service.get_health_check()

@app.get("/metrics/system")
async def get_system_metrics():
    return monitoring_service.get_system_metrics()

@app.get("/metrics/requests")
async def get_request_metrics():
    return monitoring_service.get_request_metrics()

@app.get("/metrics")
async def get_metrics_summary():
    return monitoring_service.get_metrics_summary()

@app.get("/")
async def root():
    with open("index.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/index.html")
async def read_index():
    with open("index.html", "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.get("/{file_path:path}")
async def read_static_file(file_path: str):
    # Prevent directory traversal
    file_path = os.path.normpath(file_path)
    full_path = os.path.join(".", file_path)
    
    if os.path.exists(full_path) and os.path.isfile(full_path):
        # Check file extension to determine how to serve it
        if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg', '.ico')):
            # Serve image files as binary
            with open(full_path, "rb") as f:
                content = f.read()
            # Determine correct media type based on file extension
            if file_path.lower().endswith('.jpg') or file_path.lower().endswith('.jpeg'):
                media_type = "image/jpeg"
            elif file_path.lower().endswith('.png'):
                media_type = "image/png"
            elif file_path.lower().endswith('.gif'):
                media_type = "image/gif"
            elif file_path.lower().endswith('.bmp'):
                media_type = "image/bmp"
            elif file_path.lower().endswith('.svg'):
                media_type = "image/svg+xml"
            elif file_path.lower().endswith('.ico'):
                media_type = "image/x-icon"
            else:
                media_type = "image/" + file_path.split(".")[-1]
            return Response(content=content, media_type=media_type)
        elif file_path.lower().endswith(('.woff', '.woff2', '.ttf', '.eot')):
            # Serve font files as binary
            with open(full_path, "rb") as f:
                content = f.read()
            # Determine correct media type based on file extension
            if file_path.lower().endswith('.woff'):
                media_type = "font/woff"
            elif file_path.lower().endswith('.woff2'):
                media_type = "font/woff2"
            elif file_path.lower().endswith('.ttf'):
                media_type = "font/ttf"
            elif file_path.lower().endswith('.eot'):
                media_type = "font/eot"
            else:
                media_type = "font/" + file_path.split(".")[-1]
            return Response(content=content, media_type=media_type)
        elif file_path.lower().endswith('.js'):
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()
            return Response(content=content, media_type="application/javascript")
        elif file_path.lower().endswith('.css'):
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()
            return Response(content=content, media_type="text/css")
        elif file_path.lower().endswith('.html'):
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()
            return HTMLResponse(content=content)
        else:
            # For other files, try to read as text first, then as binary
            try:
                with open(full_path, "r", encoding="utf-8") as f:
                    content = f.read()
                return Response(content=content)
            except UnicodeDecodeError:
                # If text reading fails, serve as binary
                with open(full_path, "rb") as f:
                    content = f.read()
                return Response(content=content)
    else:
        raise HTTPException(status_code=404, detail="File not found")