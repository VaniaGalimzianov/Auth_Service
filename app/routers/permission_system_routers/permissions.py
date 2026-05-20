from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.core.security import PermissionChecker, get_user_info_by_token
from app.repositories import get_permission_system_repo, PermissionSystemRepository
from app.schemas import UserTokenData, CreatePermission, PermissionResponse, PermissionsResponse, SimpleResponse, \
    RemovePermissionForUser
from app.services import PermissionSystemService

router = APIRouter(
    tags=["Permission system - permissions"],
    responses={404: {"description": "Not found"}},
)


@router.post("/", response_model=PermissionResponse, status_code=201)
@PermissionChecker(["object:read", "action:read", "permission:read", "permission:create"])
async def create_permission(
        data: CreatePermission,
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Создание разрешения"""
    new_permission = await PermissionSystemService.create_permission(permission_info=data, pr_s_repo=pr_s_repo)
    if not new_permission:
        raise HTTPException(status_code=500, detail="Failed to create permission")
    return {
        "status": True,
        "message": "Permission created successfully",
        "permission": new_permission.model_dump(mode="json"),
    }


@router.get("/", response_model=PermissionsResponse)
@PermissionChecker(["permission:read", "object:read", "action:read"])
async def get_all_permissions(
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Получение всех разрешений"""
    permissions = await PermissionSystemService.get_all_permissions(pr_s_repo=pr_s_repo)
    return {
        "status": True,
        "message": "Permissions retrieved successfully",
        "permissions": [perm.model_dump(mode="json") for perm in permissions],
    }


@router.delete("/{permission_id}", response_model=SimpleResponse)
@PermissionChecker(["permission:delete", "permission:read"])
async def delete_permission(
        permission_id: str,
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Удаление разрешения по ID"""
    try:
        UUID(permission_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid permission ID format")

    success = await PermissionSystemService.delete_permission(permission_id=permission_id, pr_s_repo=pr_s_repo)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete permission")
    return {
        "status": True,
        "message": "Permission deleted successfully",
    }


@router.post("/user/")
@PermissionChecker(["permission:assign", "permission:read"])
async def assign_removing_permissions_to_user(
        data: RemovePermissionForUser,
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Назначение запрета! на разрешения пользователю"""
    success = await PermissionSystemService.assign_removing_permissions_to_user(
        permission_data=data,
        pr_s_repo=pr_s_repo,
    )
    if not success:
        raise HTTPException(status_code=500, detail="Failed to assign removing permissions to user")
    return {
        "status": True,
        "message": "Removing permissions assigned to user successfully",
    }
