from sqlalchemy import select, insert

from src.models import Base, User, Status, Account
from src.database import bind
from src.auth import get_password_hash
from src.service import get_user
from src.config import settings


async def init_db(app):
    async with bind.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        stmt = select(User).filter_by(email=settings.admin_email)
        result = await conn.execute(stmt)
        admin = result.scalar()
        if not admin:
            password_2 = get_password_hash(settings.admin_password)
            admin = await conn.execute(
                insert(User).values(
                    email=settings.admin_email,
                    full_name="Admin",
                    password=password_2,
                    status=Status.ADMIN.value,
                )
            )
        stmt = select(User).filter_by(email=settings.user_email)
        result = await conn.execute(stmt)
        user = result.scalar()
        if not user:
            password_1 = get_password_hash(settings.user_password)
            user = await conn.execute(
                insert(User).values(
                    email=settings.user_email,
                    full_name="User",
                    password=password_1,
                    status=Status.USER.value,
                ).returning(User.id)
            )
            row = user.mappings().first()
            user_id = row["id"]
        stmt = select(Account).filter_by(user_id=user_id, name="1")
        result = await conn.execute(stmt)
        account = result.scalar()
        if not account:
            account = await conn.execute(
                insert(Account).values(
                    user_id=user_id,
                    name="1",
                    balance=0
                )
            )
        await conn.commit()
