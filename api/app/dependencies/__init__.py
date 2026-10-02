"""Authentication dependencies for FastAPI.

This module exports dependencies for:
- get_current_user: Extracts user from JWT token in Authorization header
- get_current_active_user: Verifies user is active
- require_permission: Factory for permission-based access control

Requirements validated:
- 2.3: Inactive user login returns 403
- 4.1: Valid token returns current user
- 4.2: Invalid/expired token returns 401
- 4.3: Missing token returns 401
- 8.4: Insufficient permission returns 403
"""

from app.dependencies.auth import get_current_user, get_current_active_user, require_permission

__all__ = ["get_current_user", "get_current_active_user", "require_permission"]
