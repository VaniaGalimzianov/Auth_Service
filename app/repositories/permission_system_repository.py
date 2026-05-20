from fastapi import Depends
from sqlalchemy import select, insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import lprint
from app.database import (get_async_session, User, PermSysObjects, PermSysActions, PermSysPermissions, PermSysRoles,
                          PermSysRemovedPermissionsUser)
from app.schemas import (CreateObject, ObjectOut, CreateAction, ActionOut, CreatePermission, PermissionOut,
                         CreateRole, RoleOut, RemovePermissionForUser)


async def get_permission_system_repo(session: AsyncSession = Depends(get_async_session)):
    return PermissionSystemRepository(session)


class PermissionSystemRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_object(self, object_info: CreateObject) -> ObjectOut | None:
        new_object = PermSysObjects(
            code=object_info.code,
            title=object_info.title,
            description=object_info.description,
        )
        self.session.add(new_object)
        try:
            await self.session.commit()
            await self.session.refresh(new_object)
            lprint.info("New permission system object created:", new_object.code)
            return ObjectOut.model_validate(new_object, from_attributes=True)
        except Exception as e:
            lprint.error(f"Error creating permission system object {object_info.code}: {str(e)}")
            await self.session.rollback()
            return None

    async def get_all_objects(self) -> list[ObjectOut]:
        result = await self.session.execute(
            select(PermSysObjects)
        )
        objects = result.scalars().all()
        lprint.info(f"Retrieved {len(objects)} permission system objects")
        return [ObjectOut.model_validate(obj, from_attributes=True) for obj in objects]

    async def create_action(self, action_info: CreateAction) -> ActionOut | None:
        new_action = PermSysActions(
            code=action_info.code,
            title=action_info.title,
            description=action_info.description,
        )
        self.session.add(new_action)
        try:
            await self.session.commit()
            await self.session.refresh(new_action)
            lprint.info("New permission system action created:", new_action.code)
            return ActionOut.model_validate(new_action, from_attributes=True)
        except Exception as e:
            lprint.error(f"Error creating permission system action {action_info.code}: {str(e)}")
            await self.session.rollback()
            return None

    async def get_all_actions(self) -> list[ActionOut]:
        result = await self.session.execute(
            select(PermSysActions)
        )
        actions = result.scalars().all()
        lprint.info(f"Retrieved {len(actions)} permission system actions")
        return [ActionOut.model_validate(act, from_attributes=True) for act in actions]

    async def create_permission(self, permission_info: CreatePermission) -> PermissionOut | None:
        new_permission = PermSysPermissions(
            object_id=permission_info.object_id,
            action_id=permission_info.action_id,
        )
        self.session.add(new_permission)
        try:
            await self.session.commit()
            await self.session.refresh(new_permission)
            result = await self.session.execute(
                select(PermSysPermissions)
                .options(
                    selectinload(PermSysPermissions.object),
                    selectinload(PermSysPermissions.action),
                )
                .where(PermSysPermissions.id == new_permission.id)
            )
            loaded_permission = result.scalars().one()
            lprint.info("New permission system permission created")
            return PermissionOut.model_validate(loaded_permission, from_attributes=True)
        except Exception as e:
            lprint.error(f"Error creating permission system permission: {str(e)}")
            await self.session.rollback()
            return None

    async def get_all_permissions(self) -> list[PermissionOut]:
        result = await self.session.execute(
            select(PermSysPermissions)
            .options(
                selectinload(PermSysPermissions.object),
                selectinload(PermSysPermissions.action)
            )
        )
        permissions = result.scalars().all()
        lprint.info(f"Retrieved {len(permissions)} permission system permissions")
        return [PermissionOut.model_validate(perm, from_attributes=True) for perm in permissions]

    async def delete_permission(self, permission_id: str) -> bool:
        result = await self.session.execute(
            select(PermSysPermissions).where(PermSysPermissions.id == permission_id)
        )
        permission = result.scalars().first()
        if not permission:
            lprint.warning(f"Permission with id {permission_id} not found for deletion")
            return False
        await self.session.delete(permission)
        try:
            await self.session.commit()
            lprint.info(f"Permission with id {permission_id} deleted successfully")
            return True
        except Exception as e:
            lprint.error(f"Error deleting permission with id {permission_id}: {str(e)}")
            await self.session.rollback()
            return False

    async def assign_removing_permissions_to_user(self, data: RemovePermissionForUser) -> bool:
        new_removing_perm = PermSysRemovedPermissionsUser(
            user_id=data.user_id,
            permission_id=data.permission_id,
        )
        self.session.add(new_removing_perm)
        try:
            await self.session.commit()
            lprint.info(f"Assigned removing permission {data.permission_id} to user {data.user_id}")
            return True
        except Exception as e:
            lprint.error(f"Error assigning removing permission {data.permission_id} to user {data.user_id}: {str(e)}")
            await self.session.rollback()
            return False

    async def create_role(self, role_info: CreateRole) -> RoleOut | None:
        new_role = PermSysRoles(
            code=role_info.code,
            title=role_info.title,
            description=role_info.description,
        )
        self.session.add(new_role)

        try:
            await self.session.flush()
            if role_info.permissions_ids:
                # опционально: убедимся, что permissions существуют
                result = await self.session.execute(
                    select(PermSysPermissions.id).where(PermSysPermissions.id.in_(role_info.permissions_ids))
                )
                perm_ids = list(result.scalars().all())

                secondary = PermSysRoles.permissions.property.secondary  # association table
                await self.session.execute(
                    insert(secondary),
                    [{"role_id": new_role.id, "permission_id": pid} for pid in perm_ids],
                )

            await self.session.commit()
            await self.session.refresh(new_role)
            result = await self.session.execute(
                select(PermSysRoles)
                .options(
                    selectinload(PermSysRoles.permissions).selectinload(PermSysPermissions.object),
                    selectinload(PermSysRoles.permissions).selectinload(PermSysPermissions.action)
                )
                .where(PermSysRoles.id == new_role.id)
            )
            new_role = result.scalars().one()
            new_role_code = new_role.code
            lprint.info("New permission system role created:", new_role_code)
            return RoleOut.model_validate(new_role, from_attributes=True)
        except Exception as e:
            lprint.error(f"Error creating permission system role {role_info.code}: {str(e)}")
            await self.session.rollback()
            return None

    async def get_all_roles(self) -> list[RoleOut]:
        result = await self.session.execute(
            select(PermSysRoles)
            .options(
                selectinload(PermSysRoles.permissions).selectinload(PermSysPermissions.object),
                selectinload(PermSysRoles.permissions).selectinload(PermSysPermissions.action)
            )
        )
        roles = result.scalars().all()
        lprint.info(f"Retrieved {len(roles)} permission system roles")
        return [RoleOut.model_validate(role, from_attributes=True) for role in roles]

    async def delete_role(self, role_id: str) -> bool:
        result = await self.session.execute(
            select(PermSysRoles).where(PermSysRoles.id == role_id)
        )
        role = result.scalars().first()
        if not role:
            lprint.warning(f"Role with id {role_id} not found for deletion")
            return False
        await self.session.delete(role)
        try:
            await self.session.commit()
            lprint.info(f"Role with id {role_id} deleted successfully")
            return True
        except Exception as e:
            lprint.error(f"Error deleting role with id {role_id}: {str(e)}")
            await self.session.rollback()
            return False

    async def add_role_to_user(self, user_id: str, role_id: str) -> bool:
        result = await self.session.execute(
            select(User).where(User.id == user_id).options(selectinload(User.roles))
        )
        user = result.scalars().first()
        if not user:
            lprint.warning(f"User with id {user_id} not found for adding role")
            return False

        result = await self.session.execute(
            select(PermSysRoles).where(PermSysRoles.id == role_id)
        )
        role = result.scalars().first()
        if not role:
            lprint.warning(f"Role with id {role_id} not found for adding to user {user_id}")
            return False

        if role in user.roles:
            lprint.info(f"User {user_id} already has role {role_id}")
            return True

        user.roles.append(role)
        try:
            await self.session.commit()
            lprint.info(f"Role {role_id} added to user {user_id} successfully")
            return True
        except Exception as e:
            lprint.error(f"Error adding role {role_id} to user {user_id}: {str(e)}")
            await self.session.rollback()
            return False
