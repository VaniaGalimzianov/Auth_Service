from fastapi import APIRouter, Depends, HTTPException

from app.core.security import PermissionChecker, get_user_info_by_token
from app.repositories import get_permission_system_repo, PermissionSystemRepository
from app.schemas import CreateObject, UserTokenData, ObjectResponse, ObjectsResponse
from app.services import PermissionSystemService

router = APIRouter(
    tags=["Permission system - objects"],
    responses={404: {"description": "Not found"}},
)


@router.post("/", response_model=ObjectResponse, status_code=201)
@PermissionChecker(["object:create", "object:read"])
async def create_object(
        data: CreateObject,
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Создание объекта"""
    new_object = await PermissionSystemService.create_object(object_info=data, pr_s_repo=pr_s_repo)
    if not new_object:
        raise HTTPException(status_code=500, detail="Failed to create object")
    return {
        "status": True,
        "message": "Object created successfully",
        "object": new_object.model_dump(mode="json"),
    }


@router.get("/", response_model=ObjectsResponse)
@PermissionChecker(["object:read"])
async def get_all_objects(
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Получение всех объектов"""
    objects = await PermissionSystemService.get_all_objects(pr_s_repo=pr_s_repo)
    return {
        "status": True,
        "message": "Objects retrieved successfully",
        "objects": [obj.model_dump(mode="json") for obj in objects],
    }
