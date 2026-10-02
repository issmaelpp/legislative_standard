"""Role-Based Access Control (RBAC) service for permission management.

This module provides the RBACService class for checking user permissions
based on their assigned roles.

Requirements validated:
- 8.1: System defines roles: administrador, legislador, editor, ciudadano
- 8.2: Permissions assigned according to role matrix
- 8.4: Insufficient permission returns 403
- 9.5: Role permission verification
"""

import logging
from typing import List
from sqlmodel import Session, select

from app.models.user import User, Role, Permission, ROLE_PERMISSIONS

logger = logging.getLogger("rbac")


class RBACService:
    """Service for Role-Based Access Control operations.

    This service handles permission checks and role management for users.

    Attributes:
        session: Database session for user queries.
    """

    def __init__(self, session: Session):
        """Initialize RBACService with database session.

        Args:
            session: SQLModel Session for database operations.
        """
        self.session = session

    def check_permission(self, user: User, permission: Permission) -> bool:
        """Check if a user has a specific permission.

        Args:
            user: The User to check permissions for.
            permission: The Permission to verify.

        Returns:
            True if user has the permission, False otherwise.

        Note:
            - Superusers have all permissions.
            - Requirement 8.2: Permissions are role-based.
        """
        # Superusers have all permissions
        if user.is_superuser:
            return True

        # Get permissions for user's role
        role_permissions = self.get_role_permissions(user.role)
        return permission in role_permissions

    def get_role_permissions(self, role: Role) -> List[Permission]:
        """Get all permissions assigned to a role.

        Args:
            role: The Role to get permissions for.

        Returns:
            List of Permission objects assigned to the role.

        Note:
            - Requirement 8.1: Roles are predefined.
            - Requirement 8.2: Permission matrix is enforced.
        """
        return ROLE_PERMISSIONS.get(role, [])

    def assign_role(self, user_id: str, role: Role) -> User:
        """Assign a new role to a user.

        Args:
            user_id: The UUID of the user to update.
            role: The new Role to assign.

        Returns:
            The updated User object.

        Raises:
            ValueError: If user is not found.

        Note:
            - Requirement 9.5: Role assignment is immediate.
        """
        user = self.session.get(User, user_id)
        if not user:
            raise ValueError(f"User with id {user_id} not found")

        user.role = role
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user
