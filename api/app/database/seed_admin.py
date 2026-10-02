from sqlmodel import Session, select

from app.db import engine, init_db
from app.models.user import User, Role
from app.core.security import SecurityUtils

DEFAULT_ADMIN_EMAIL = "admin@legislative.org"
DEFAULT_ADMIN_PASSWORD = "Admin123!"


def seed_admin(email: str = None, password: str = None):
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


def seed_test_users():
    init_db()

    with Session(engine) as session:
        existing_legislador = session.exec(
            select(User).where(User.role == Role.LEGISLADOR)
        ).first()
        if existing_legislador:
            print("Test users already exist. Skipping.")
            return

        test_users = [
            {
                "email": "legislador1@concejo.org",
                "password": "Legis123!",
                "full_name": "Carlos Diputado Gomez",
                "role": Role.LEGISLADOR,
            },
            {
                "email": "legislador2@concejo.org",
                "password": "Legis123!",
                "full_name": "Maria Concejal Lopez",
                "role": Role.LEGISLADOR,
            },
            {
                "email": "legislador3@concejo.org",
                "password": "Legis123!",
                "full_name": "Juan Edil Martinez",
                "role": Role.LEGISLADOR,
            },
            {
                "email": "editor1@concejo.org",
                "password": "Editor123!",
                "full_name": "Ana Editora Fernandez",
                "role": Role.EDITOR,
            },
            {
                "email": "editor2@concejo.org",
                "password": "Editor123!",
                "full_name": "Pedro Redactor Diaz",
                "role": Role.EDITOR,
            },
            {
                "email": "ciudadano1@email.com",
                "password": "Ciudad123!",
                "full_name": "Laura Vecina Rodriguez",
                "role": Role.CIUDADANO,
            },
            {
                "email": "ciudadano2@email.com",
                "password": "Ciudad123!",
                "full_name": "Roberto Publico Sanchez",
                "role": Role.CIUDADANO,
            },
        ]

        created = 0
        for tu in test_users:
            existing = session.exec(
                select(User).where(User.email == tu["email"])
            ).first()
            if existing:
                continue
            hashed = SecurityUtils.hash_password(tu["password"])
            user = User(
                email=tu["email"],
                hashed_password=hashed,
                full_name=tu["full_name"],
                role=tu["role"],
                is_active=True,
                is_superuser=False,
            )
            session.add(user)
            created += 1

        session.commit()
        print(f"Created {created} test users ({len(test_users)} total registered).")


if __name__ == "__main__":
    seed_admin()
    seed_test_users()
