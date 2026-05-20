from .auth import router as auth_router
from .users import router as users_router
from .permission_system_routers import actions_router, permissions_router, objects_router, roles_router
from .health import router as health_router


__all__ = [
    "auth_router", "users_router",
    "actions_router", "permissions_router", "objects_router", "roles_router",
    "health_router",
]
