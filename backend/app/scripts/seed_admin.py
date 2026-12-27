import asyncio

from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import async_session_factory, engine
from app.core.security import hash_password
from app.models.user import User, UserRole


async def seed_admin() -> None:
    settings = get_settings()
    email = settings.default_admin_email.strip().lower()

    try:
        async with async_session_factory() as session:
            result = await session.execute(select(User).where(User.email == email))
            existing = result.scalar_one_or_none()
            if existing is not None:
                print(f"Admin user already exists: {email}")
                return

            admin = User(
                email=email,
                full_name=settings.default_admin_name.strip(),
                password_hash=hash_password(settings.default_admin_password),
                role=UserRole.ADMIN.value,
                is_active=True,
            )
            session.add(admin)
            await session.commit()
            print(f"Created default admin user: {email}")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_admin())
