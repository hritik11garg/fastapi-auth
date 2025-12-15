from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from app.models.user import User, RefreshToken
from app.security import hash_token
from datetime import datetime, timedelta
from app.core.config import settings

async def get_user_by_email(db: AsyncSession, email: str):
    q = select(User).where(User.email == email)
    res = await db.execute(q)
    return res.scalars().first()

async def get_user(db: AsyncSession, user_id: int):
    q = select(User).where(User.id == user_id)
    res = await db.execute(q)
    return res.scalars().first()

async def create_user(db: AsyncSession, email: str, password_hash: str):
    user = User(email=email, password_hash=password_hash)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

async def create_refresh_token(db: AsyncSession, user: User, token_id: str, raw_token: str, device_info: str | None = None):
    expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    token_hash = hash_token(raw_token)
    db_token = RefreshToken(token_id=token_id, user_id=user.id, token_hash=token_hash, device_info=device_info, expires_at=expires_at)
    db.add(db_token)
    await db.commit()
    await db.refresh(db_token)
    return db_token

async def get_refresh_token_by_id(db: AsyncSession, token_id: str):
    q = select(RefreshToken).where(RefreshToken.token_id == token_id)
    res = await db.execute(q)
    return res.scalars().first()

async def revoke_refresh_token(db: AsyncSession, token_id: str):
    q = update(RefreshToken).where(RefreshToken.token_id == token_id).values(revoked=True)
    await db.execute(q)
    await db.commit()
    return True

async def revoke_all_refresh_tokens_for_user(db: AsyncSession, user_id: int):
    q = update(RefreshToken).where(RefreshToken.user_id == user_id).values(revoked=True)
    await db.execute(q)
    await db.commit()
    return True

async def delete_expired_tokens(db: AsyncSession):
    q = delete(RefreshToken).where(RefreshToken.expires_at < datetime.utcnow())
    await db.execute(q)
    await db.commit()


async def update_user_password(db: AsyncSession, user_id: int, new_hashed: str):
    q = update(User).where(User.id == user_id).values(password_hash=new_hashed)
    await db.execute(q)
    await db.commit()
    return True
