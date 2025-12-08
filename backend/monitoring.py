from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import time
import psutil
import logging
from datetime import datetime
from dataclasses import dataclass
import asyncio
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SystemMetrics:
    cpu_percent: float
    memory_percent: float
    disk_usage: float
    timestamp: datetime

@dataclass
class RequestMetrics:
    path: str
    method: str
    status_code: int
    response_time: float
    timestamp: datetime
    client_ip: str

class HealthCheck(BaseModel):
    status: str
    timestamp: datetime
    uptime: float
    system_metrics: SystemMetrics

class MonitoringMiddleware:
    def __init__(self, app: FastAPI):
        self.app = app
        self.start_time = time.time()
        self.request_count = 0
        self.error_count = 0
        self.system_metrics_history = []
        self.request_metrics_history = []

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope)
        start_time = time.time()

        # Capture client IP
        client_ip = request.client.host if request.client else "unknown"

        # Process the request
        response_time = 0

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                nonlocal response_time
                response_time = time.time() - start_time
                status_code = message.get("status", 200)
                
                # Log request metrics
                req_metrics = RequestMetrics(
                    path=request.url.path,
                    method=request.method,
                    status_code=status_code,
                    response_time=response_time,
                    timestamp=datetime.utcnow(),
                    client_ip=client_ip
                )
                self.request_metrics_history.append(req_metrics)
                
                # Keep only last 100 metrics to prevent memory issues
                if len(self.request_metrics_history) > 1000:
                    self.request_metrics_history = self.request_metrics_history[-1000:]
                
                # Increment counters
                self.request_count += 1
                if status_code >= 400:
                    self.error_count += 1

            await send(message)

        await self.app(scope, receive, send_wrapper)

class MonitoringService:
    def __init__(self, auto_start_metrics_collection=False):
        self.start_time = time.time()
        self.request_count = 0
        self.error_count = 0
        self.system_metrics_history = []
        self.request_metrics_history = []
        self.auto_start_metrics_collection = auto_start_metrics_collection
        
        # Start background system metrics collection if requested
        if auto_start_metrics_collection:
            asyncio.create_task(self.collect_system_metrics())
    
    async def collect_system_metrics(self):
        """Background task to collect system metrics"""
        while True:
            try:
                cpu_percent = psutil.cpu_percent(interval=1)
                memory_percent = psutil.virtual_memory().percent
                disk_usage = psutil.disk_usage('/').percent if os.name != 'nt' else psutil.disk_usage('.').percent
                
                metrics = SystemMetrics(
                    cpu_percent=cpu_percent,
                    memory_percent=memory_percent,
                    disk_usage=disk_usage,
                    timestamp=datetime.utcnow()
                )
                
                self.system_metrics_history.append(metrics)
                
                # Keep only last 100 metrics to prevent memory issues
                if len(self.system_metrics_history) > 100:
                    self.system_metrics_history = self.system_metrics_history[-100:]
                
                # Sleep for 30 seconds before next collection
                await asyncio.sleep(30)
            except Exception as e:
                logger.error(f"Error collecting system metrics: {e}")
                await asyncio.sleep(30)
    
    def get_health_check(self) -> HealthCheck:
        """Get overall health status"""
        uptime = time.time() - self.start_time
        
        # Get latest system metrics
        latest_system_metrics = self.system_metrics_history[-1] if self.system_metrics_history else SystemMetrics(
            cpu_percent=0,
            memory_percent=0,
            disk_usage=0,
            timestamp=datetime.utcnow()
        )
        
        status = "healthy"
        if latest_system_metrics.cpu_percent > 90 or latest_system_metrics.memory_percent > 90:
            status = "degraded"
        
        return HealthCheck(
            status=status,
            timestamp=datetime.utcnow(),
            uptime=uptime,
            system_metrics=latest_system_metrics
        )
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get detailed system metrics"""
        latest = self.system_metrics_history[-1] if self.system_metrics_history else None
        
        return {
            "current_metrics": latest,
            "history": [vars(m) for m in self.system_metrics_history[-10:]],  # Last 10 metrics
            "timestamp": datetime.utcnow()
        }
    
    def get_request_metrics(self) -> Dict[str, Any]:
        """Get request metrics"""
        total_requests = len(self.request_metrics_history)
        error_requests = len([m for m in self.request_metrics_history if m.status_code >= 400])
        success_rate = (total_requests - error_requests) / total_requests * 10 if total_requests > 0 else 100
        
        avg_response_time = 0
        if self.request_metrics_history:
            avg_response_time = sum([m.response_time for m in self.request_metrics_history]) / len(self.request_metrics_history)
        
        return {
            "total_requests": total_requests,
            "error_count": error_requests,
            "success_rate": success_rate,
            "average_response_time": avg_response_time,
            "recent_requests": [vars(m) for m in self.request_metrics_history[-10:]],  # Last 10 requests
            "timestamp": datetime.utcnow()
        }
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get a summary of all metrics"""
        health = self.get_health_check()
        system_metrics = self.get_system_metrics()
        request_metrics = self.get_request_metrics()
        
        return {
            "health": {
                "status": health.status,
                "uptime": health.uptime
            },
            "system": {
                "cpu_percent": system_metrics["current_metrics"].cpu_percent if system_metrics["current_metrics"] else 0,
                "memory_percent": system_metrics["current_metrics"].memory_percent if system_metrics["current_metrics"] else 0,
                "disk_usage": system_metrics["current_metrics"].disk_usage if system_metrics["current_metrics"] else 0,
            },
            "requests": {
                "total": request_metrics["total_requests"],
                "errors": request_metrics["error_count"],
                "success_rate": request_metrics["success_rate"],
                "avg_response_time": request_metrics["average_response_time"]
            },
            "timestamp": datetime.utcnow()
        }

# Create a global monitoring service instance
# Initialize monitoring_service as None to avoid asyncio issues during import
monitoring_service = None