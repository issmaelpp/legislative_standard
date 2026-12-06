from typing import Optional

from sqlmodel import Session, select

from app.db import engine, init_db
from app.models.user import User, Role
from app.core.security import SecurityUtils

DEFAULT_ADMIN_EMAIL = "admin@legislative.org"
DEFAULT_ADMIN_PASSWORD = "Admin123!"


def seed_admin(email: Optional[str] = None, password: Optional[str] = None):
    email = email or DEFAULT_ADMIN_EMAIL
    password = password or DEFAULT_ADMIN_PASSWORD

    init_db()

    with Session(engine) as session:
        existing = session.exec(
            select(User).where(User.role == Role.ADMINISTRADOR)
        ).first()
        if existing:
            print(f"Admin user already exists: {existing.email}")
            return

        is_valid, error = SecurityUtils.validate_password_strength(password)
        if not is_valid:
            print(f"ERROR: {error}")
            return

        hashed = SecurityUtils.hash_password(password)
        admin = User(
            email=email,
            hashed_password=hashed,
            full_name="Administrador del Sistema",
            role=Role.ADMINISTRADOR,
            is_active=True,
            is_superuser=True
        )
        session.add(admin)
        session.commit()
        session.refresh(admin)
        print(f"Admin user created: {admin.email}")
        print(f"Password: {password}")
        print("Change the password after first login.")


if __name__ == "__main__":
    seed_admin()
