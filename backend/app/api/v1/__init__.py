"""
API v1 Router
"""
from fastapi import APIRouter
from app.api.v1.endpoints import (
    auth,
    products,
    inventory,
    orders,
    users,
    locations,
    ml,
    notifications,
    dashboard
)

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(inventory.router, prefix="/inventory", tags=["inventory"])
api_router.include_router(orders.router, prefix="/orders", tags=["orders"])
api_router.include_router(locations.router, prefix="/locations", tags=["locations"])
api_router.include_router(ml.router, prefix="/ml", tags=["machine learning"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])