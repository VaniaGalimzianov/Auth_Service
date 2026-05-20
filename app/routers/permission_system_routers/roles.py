from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.core.security import PermissionChecker, get_user_info_by_token
from app.repositories import get_permission_system_repo, PermissionSystemRepository
from app.schemas import UserTokenData, CreateRole, RoleResponse, RolesResponse, SimpleResponse, AddRoleToUser
from app.services import PermissionSystemService

router = APIRouter(
    tags=["Permission system - roles"],
    responses={404: {"description": "Not found"}},
)


@router.post("/", response_model=RoleResponse, status_code=201)
@PermissionChecker(["object:read", "action:read", "permission:read", "role:create", "role:read"])
async def create_role(
        data: CreateRole,
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Создание роли"""
    new_role = await PermissionSystemService.create_role(role_info=data, pr_s_repo=pr_s_repo)
    if not new_role:
        raise HTTPException(status_code=500, detail="Failed to create role")
    return {
        "status": True,
        "message": "Role created successfully",
        "role": new_role.model_dump(mode="json"),
    }


@router.get("/", response_model=RolesResponse)
@PermissionChecker(["role:read", "object:read", "action:read", "permission:read"])
async def get_all_roles(
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Получение всех ролей"""
    roles = await PermissionSystemService.get_all_roles(pr_s_repo=pr_s_repo)
    return {
        "status": True,
        "message": "Roles retrieved successfully",
        "roles": [role.model_dump(mode="json") for role in roles],
    }


@router.delete("/{role_id}", response_model=SimpleResponse)
@PermissionChecker(["role:delete", "role:read"])
async def delete_role(
        role_id: str,
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Удаление роли по ID"""
    try:
        UUID(role_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid role ID format")

    success = await PermissionSystemService.delete_role(role_id=role_id, pr_s_repo=pr_s_repo)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete role")
    return {
        "status": True,
        "message": "Role deleted successfully",
    }


@router.post("/user/", response_model=SimpleResponse)
@PermissionChecker(["role:assign", "role:read"])
async def add_role_to_user(
        data: AddRoleToUser,
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Добавление ролей пользователю"""
    success = await PermissionSystemService.add_role_to_user(
        data=data,
        pr_s_repo=pr_s_repo,
    )
    if not success:
        raise HTTPException(status_code=500, detail="Failed to add roles to user")
    return {
        "status": True,
        "message": "Roles added to user successfully",
    }
