from fastapi import APIRouter, Depends, HTTPException

from app.core.config import lprint
from app.core.security import PermissionChecker, get_user_info_by_token
from app.repositories import get_permission_system_repo, PermissionSystemRepository
from app.schemas import CreateAction, UserTokenData, ActionResponse, ActionsResponse
from app.services import PermissionSystemService

router = APIRouter(
    tags=["Permission system - actions"],
    responses={404: {"description": "Not found"}},
)


@router.post("/", response_model=ActionResponse, status_code=201)
@PermissionChecker(["action:create", "action:read"])
async def create_action(
        data: CreateAction,
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Создание действия"""
    new_action = await PermissionSystemService.create_action(action_info=data, pr_s_repo=pr_s_repo)
    if not new_action:
        raise HTTPException(status_code=500, detail="Failed to create action")
    return {
        "status": True,
        "message": "Action created successfully",
        "action": new_action.model_dump(mode="json"),
    }


@router.get("/", response_model=ActionsResponse)
@PermissionChecker(["action:read"])
async def get_all_actions(
        current_user: UserTokenData = Depends(get_user_info_by_token),  # noqa: F841
        pr_s_repo: PermissionSystemRepository = Depends(get_permission_system_repo),
):
    """Получение всех действий"""
    actions = await PermissionSystemService.get_all_actions(pr_s_repo=pr_s_repo)
    lprint.debug("Actions retrieved:", actions)
    return {
        "status": True,
        "message": "Actions retrieved successfully",
        "actions": [act.model_dump(mode="json") for act in actions],
    }
