from fastapi import APIRouter, Depends, HTTPException, status, Request, Body
from fastapi.security import (
    OAuth2PasswordRequestForm,
    HTTPBearer,
    HTTPAuthorizationCredentials,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserCreate, UserOut, Token
from app.db.session import get_db
from app.crud import user as crud_user

from app.security import (
    hash_password,
    verify_password,
    create_access_token,
    make_refresh_token_pair,
    hash_token,
    verify_token,
    decode_access_token,
    create_reset_token,
    decode_reset_token,
)

router = APIRouter()

# ✅ Explicit scheme name + auto_error disabled (important)
bearer_scheme = HTTPBearer(
    scheme_name="HTTPBearerAuth",
    auto_error=False,
)

# -----------------------------
# Register
# -----------------------------
@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate, db: AsyncSession = Depends(get_db)):
    existing = await crud_user.get_user_by_email(db, data.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = hash_password(data.password)
    return await crud_user.create_user(db, email=data.email, password_hash=hashed)


# -----------------------------
# Login
# -----------------------------
@router.post("/token", response_model=Token)
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    user = await crud_user.get_user_by_email(db, form_data.username)
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token = create_access_token(user.id)

    token_id, raw = make_refresh_token_pair()
    device_info = request.headers.get("user-agent")

    await crud_user.create_refresh_token(
        db,
        user=user,
        token_id=token_id,
        raw_token=raw,
        device_info=device_info,
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "refresh_token": f"{token_id}.{raw}",
    }


# -----------------------------
# Refresh
# -----------------------------
from datetime import datetime, timezone

@router.post("/refresh", response_model=Token)
async def refresh(payload: dict, db: AsyncSession = Depends(get_db)):
    raw_in = payload.get("refresh_token")
    if not raw_in:
        raise HTTPException(status_code=400, detail="refresh_token required")

    try:
        token_id, raw = raw_in.split(".", 1)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid refresh token format")

    row = await crud_user.get_refresh_token_by_id(db, token_id)
    if not row or row.revoked:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    if not verify_token(raw, row.token_hash):
        await crud_user.revoke_all_refresh_tokens_for_user(db, row.user_id)
        raise HTTPException(status_code=401, detail="Invalid refresh token (possible theft)")

    if row.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Refresh token expired")

    # 🔥 IMPORTANT FIX
    user = await crud_user.get_user(db, row.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    await crud_user.revoke_refresh_token(db, token_id)

    token_id_new, raw_new = make_refresh_token_pair()
    await crud_user.create_refresh_token(
        db,
        user=user,
        token_id=token_id_new,
        raw_token=raw_new,
        device_info=row.device_info,
    )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "refresh_token": f"{token_id_new}.{raw_new}",
    }


# -----------------------------
# Logout
# -----------------------------
@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(payload: dict = Body(...), db: AsyncSession = Depends(get_db)):
    raw_in = payload.get("refresh_token")
    if not raw_in:
        return

    try:
        token_id, _ = raw_in.split(".", 1)
    except ValueError:
        return

    await crud_user.revoke_refresh_token(db, token_id)


# -----------------------------
# Current user (Bearer auth)
# -----------------------------
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    token = credentials.credentials

    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


# -----------------------------
# /me
# -----------------------------
@router.get("/me", response_model=UserOut)
async def read_users_me(current_user=Depends(get_current_user)):
    return current_user


# -----------------------------
# Admin check
# -----------------------------
async def require_superuser(current_user=Depends(get_current_user)):
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Insufficient privileges")
    return current_user


@router.get("/admin-only")
async def admin_only_route(current_user=Depends(require_superuser)):
    return {"msg": "hello admin", "user_id": current_user.id}


# -----------------------------
# Forgot password
# -----------------------------
@router.post("/forgot-password")
async def forgot_password(payload: dict = Body(...), db: AsyncSession = Depends(get_db)):
    email = payload.get("email")
    if not email:
        return {"msg": "If the email exists, a reset link was sent."}

    user = await crud_user.get_user_by_email(db, email)
    if not user:
        return {"msg": "If the email exists, a reset link was sent."}

    reset_token = create_reset_token(user.id)
    reset_link = f"https://example.com/reset-password?token={reset_token}"

    await _send_reset_email(email, reset_link)
    return {"msg": "If the email exists, a reset link was sent."}


# -----------------------------
# Reset password
# -----------------------------
@router.post("/reset-password")
async def reset_password(payload: dict = Body(...), db: AsyncSession = Depends(get_db)):
    token = payload.get("token")
    new_password = payload.get("new_password")

    if not token or not new_password:
        raise HTTPException(status_code=400, detail="token and new_password required")

    try:
        user_id = decode_reset_token(token)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    user = await crud_user.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    await crud_user.update_user_password(db, user.id, hash_password(new_password))
    return {"msg": "Password reset successful"}


# -----------------------------
# Email (dev only)
# -----------------------------
async def _send_reset_email(to_email: str, reset_link: str):
    print(f"Reset link for {to_email}: {reset_link}")
