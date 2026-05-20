from .actions import router as actions_router
from .permissions import router as permissions_router
from .objects import router as objects_router
from .roles import router as roles_router

__all__ = [
    "actions_router",
    "permissions_router",
    "objects_router",
    "roles_router",
]
