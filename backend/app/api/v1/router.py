from fastapi import APIRouter

from app.api.v1.routes import (
    auth,
    components,
    dashboards,
    device_configs,
    device_registration,
    devices,
    gpio_configurations,
    health,
    mqtt_auth,
    projects,
    realtime,
    shadows,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router)
api_router.include_router(projects.router)
api_router.include_router(devices.router)
api_router.include_router(components.router)
api_router.include_router(gpio_configurations.router)
api_router.include_router(device_configs.router)
api_router.include_router(shadows.router)
api_router.include_router(dashboards.router)
api_router.include_router(device_registration.router)
api_router.include_router(mqtt_auth.router)
api_router.include_router(realtime.router)
