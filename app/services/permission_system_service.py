from app.core.config import lprint
from app.repositories import PermissionSystemRepository
from app.schemas import (CreateObject, ObjectOut, CreateAction, ActionOut, CreatePermission, PermissionOut,
                         CreateRole, RoleOut, RemovePermissionForUser, AddRoleToUser)


class PermissionSystemService:
    @classmethod
    async def create_object(cls, object_info: CreateObject, pr_s_repo: PermissionSystemRepository) -> ObjectOut | None:
        try:
            new_object = await pr_s_repo.create_object(object_info=object_info)
            return new_object
        except Exception as e:
            lprint.error(f"Service error creating permission system object {object_info.code}: {str(e)}")
            return None

    @classmethod
    async def get_all_objects(cls, pr_s_repo: PermissionSystemRepository) -> list[ObjectOut]:
        try:
            objects = await pr_s_repo.get_all_objects()
            return objects
        except Exception as e:
            lprint.error(f"Service error retrieving permission system objects: {str(e)}")
            return []

    @classmethod
    async def create_action(cls, action_info: CreateAction, pr_s_repo: PermissionSystemRepository) -> ActionOut | None:
        try:
            new_action = await pr_s_repo.create_action(action_info=action_info)
            return new_action
        except Exception as e:
            lprint.error(f"Service error creating permission system action {action_info.code}: {str(e)}")
            return None

    @classmethod
    async def get_all_actions(cls, pr_s_repo: PermissionSystemRepository) -> list[ActionOut]:
        try:
            actions = await pr_s_repo.get_all_actions()
            return actions
        except Exception as e:
            lprint.error(f"Service error retrieving permission system actions: {str(e)}")
            return []

    @classmethod
    async def create_permission(
        cls, permission_info: CreatePermission, pr_s_repo: PermissionSystemRepository
    ) -> PermissionOut | None:
        try:
            new_permission = await pr_s_repo.create_permission(permission_info=permission_info)
            return new_permission
        except Exception as e:
            lprint.error(f"Service error creating permission system permission: {str(e)}")
            return None

    @classmethod
    async def get_all_permissions(cls, pr_s_repo: PermissionSystemRepository) -> list[PermissionOut]:
        try:
            permissions = await pr_s_repo.get_all_permissions()
            return permissions
        except Exception as e:
            lprint.error(f"Service error retrieving permission system permissions: {str(e)}")
            return []

    @classmethod
    async def delete_permission(
        cls, permission_id: str, pr_s_repo: PermissionSystemRepository
    ) -> bool:
        try:
            result = await pr_s_repo.delete_permission(permission_id=permission_id)
            return result
        except Exception as e:
            lprint.error(f"Service error deleting permission system permission {permission_id}: {str(e)}")
            return False

    @classmethod
    async def assign_removing_permissions_to_user(
            cls, permission_data: RemovePermissionForUser, pr_s_repo: PermissionSystemRepository
    ) -> bool:
        try:
            result = await pr_s_repo.assign_removing_permissions_to_user(data=permission_data)
            return result
        except Exception as e:
            lprint.error(f"Service error assigning/removing permissions to/from user: {str(e)}")
            return False

    @classmethod
    async def create_role(
        cls, role_info: CreateRole, pr_s_repo: PermissionSystemRepository
    ) -> RoleOut | None:
        try:
            new_role = await pr_s_repo.create_role(role_info=role_info)
            return new_role
        except Exception as e:
            lprint.error(f"Service error creating permission system role {role_info.code}: {str(e)}")
            return None

    @classmethod
    async def get_all_roles(cls, pr_s_repo: PermissionSystemRepository) -> list[RoleOut]:
        try:
            roles = await pr_s_repo.get_all_roles()
            return roles
        except Exception as e:
            lprint.error(f"Service error retrieving permission system roles: {str(e)}")
            return []

    @classmethod
    async def delete_role(cls, role_id: str, pr_s_repo: PermissionSystemRepository) -> bool:
        try:
            result = await pr_s_repo.delete_role(role_id=role_id)
            return result
        except Exception as e:
            lprint.error(f"Service error deleting permission system role {role_id}: {str(e)}")
            return False

    @classmethod
    async def add_role_to_user(cls, data: AddRoleToUser, pr_s_repo: PermissionSystemRepository) -> bool:
        try:
            result = await pr_s_repo.add_role_to_user(user_id=data.user_id, role_id=data.role_id)
            return result
        except Exception as e:
            lprint.error(f"Service error adding role {data.user_id} to user {data.role_id}: {str(e)}")
            return False
