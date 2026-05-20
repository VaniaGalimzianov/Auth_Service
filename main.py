import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import setup_logging
from app.middleware import DocsAuthMiddleware
from app.routers import (auth_router, users_router, actions_router, permissions_router, objects_router, roles_router,
                         health_router)


# Инициализация логирования
setup_logging()


app = FastAPI(
    title="Auth Service",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# кастомные middleware
app.add_middleware(DocsAuthMiddleware)

# routers
app.include_router(health_router, prefix="/health")
app.include_router(auth_router, prefix="/auth")
app.include_router(users_router, prefix="/user")
app.include_router(actions_router, prefix="/perm_sys/actions")
app.include_router(permissions_router, prefix="/perm_sys/permissions")
app.include_router(objects_router, prefix="/perm_sys/objects")
app.include_router(roles_router, prefix="/perm_sys/roles")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
