"""Authentication API endpoints with JWT tokens and in-memory fallback for resilient local development."""

import hashlib
import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from app.api.v1.jwt import create_access_token, decode_access_token

router = APIRouter()
security = HTTPBearer(auto_error=False)

# ── In-Memory User Store (Thread-safe dict fallback) ──────────────────────────
# Pre-populated with demo accounts for immediate testing
_HASH_SALT = "hireflow_auth_salt_2026"


def _hash_password(pw: str) -> str:
    return hashlib.sha256(f"{pw}{_HASH_SALT}".encode()).hexdigest()


_USERS_DB: dict[str, dict[str, Any]] = {
    "recruiter@hireflow.ai": {
        "id": "u-001-recruiter",
        "name": "Sarah Connor",
        "email": "recruiter@hireflow.ai",
        "role": "Recruiter",
        "avatar": None,
        "password_hash": _hash_password("DemoRecruiter123!"),
        "created_at": datetime.now(UTC).isoformat(),
    },
    "admin@hireflow.ai": {
        "id": "u-002-admin",
        "name": "Alexander Vance",
        "email": "admin@hireflow.ai",
        "role": "Admin",
        "avatar": None,
        "password_hash": _hash_password("DemoAdmin123!"),
        "created_at": datetime.now(UTC).isoformat(),
    },
}

# ── Schemas ───────────────────────────────────────────────────────────────────


class SignupRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    role: str | None = "Recruiter"


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str
    remember_me: bool | None = False


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    avatar: str | None = None
    created_at: str


class AuthResponse(BaseModel):
    token: str
    token_type: str = "bearer"
    user: UserResponse


class GoogleAuthRequest(BaseModel):
    email: str | None = "recruiter.google@hireflow.ai"
    name: str | None = "Google Recruiter"
    role: str | None = "Recruiter"
    avatar: str | None = None
    credential: str | None = None


# ── Dependency ────────────────────────────────────────────────────────────────


async def get_authenticated_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
) -> UserResponse | None:
    """Extract and validate the current user from the Authorization Bearer JWT."""
    if not credentials or not credentials.credentials:
        return None

    payload = decode_access_token(credentials.credentials)
    if not payload:
        return None

    email = str(payload.get("email") or "")
    user_id = str(payload.get("sub") or "")
    role = str(payload.get("role") or "Recruiter")

    if email and email.lower() in _USERS_DB:
        user = _USERS_DB[email.lower()]
        return UserResponse(
            id=str(user["id"]),
            name=str(user["name"]),
            email=str(user["email"]),
            role=str(user.get("role") or "Recruiter"),
            avatar=str(user.get("avatar")) if user.get("avatar") else None,
            created_at=str(user.get("created_at") or datetime.now(UTC).isoformat()),
        )

    # If user was created in an earlier session or external token, reconstruct from JWT claims
    return UserResponse(
        id=user_id or f"u-{uuid.uuid4().hex[:8]}",
        name=(email or "User").split("@")[0].capitalize(),
        email=email or "user@hireflow.ai",
        role=role,
        avatar=None,
        created_at=datetime.now(UTC).isoformat(),
    )


# ── Routes ────────────────────────────────────────────────────────────────────


@router.post("/google", response_model=AuthResponse)
async def google_auth(payload: GoogleAuthRequest) -> AuthResponse:
    email_clean = (payload.email or "recruiter.google@hireflow.ai").strip().lower()
    name = (payload.name or "Google Recruiter").strip()
    role = payload.role or "Recruiter"
    avatar = (
        payload.avatar
        or "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&auto=format&fit=crop&q=80"
    )

    user = _USERS_DB.get(email_clean)
    if not user:
        user_id = f"u-goog-{uuid.uuid4().hex[:8]}"
        user = {
            "id": user_id,
            "name": name,
            "email": email_clean,
            "role": role,
            "avatar": avatar,
            "password_hash": None,
            "created_at": datetime.now(UTC).isoformat(),
        }
        _USERS_DB[email_clean] = user
    else:
        if name:
            user["name"] = name
        if avatar:
            user["avatar"] = avatar

    u_id = str(user["id"])
    u_email = str(user["email"])
    u_role = str(user.get("role") or "Recruiter")
    u_name = str(user.get("name") or name)
    u_avatar = str(user.get("avatar")) if user.get("avatar") else None
    u_created = str(user.get("created_at") or datetime.now(UTC).isoformat())

    token = create_access_token(
        user_id=u_id,
        email=u_email,
        role=u_role,
    )

    return AuthResponse(
        token=token,
        token_type="bearer",
        user=UserResponse(
            id=u_id,
            name=u_name,
            email=u_email,
            role=u_role,
            avatar=u_avatar,
            created_at=u_created,
        ),
    )


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def signup(payload: SignupRequest) -> AuthResponse:
    email_clean = payload.email.strip().lower()
    if email_clean in _USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email address already exists.",
        )

    user_id = f"u-{uuid.uuid4().hex[:8]}"
    name_str = payload.name.strip()
    role_str = payload.role or "Recruiter"
    created_at_str = datetime.now(UTC).isoformat()

    new_user: dict[str, Any] = {
        "id": user_id,
        "name": name_str,
        "email": email_clean,
        "role": role_str,
        "avatar": None,
        "password_hash": _hash_password(payload.password),
        "created_at": created_at_str,
    }
    _USERS_DB[email_clean] = new_user

    token = create_access_token(
        user_id=user_id,
        email=email_clean,
        role=role_str,
    )

    return AuthResponse(
        token=token,
        token_type="bearer",
        user=UserResponse(
            id=user_id,
            name=name_str,
            email=email_clean,
            role=role_str,
            avatar=None,
            created_at=created_at_str,
        ),
    )


@router.post("/login", response_model=AuthResponse)
async def login(payload: LoginRequest) -> AuthResponse:
    email_clean = payload.email.strip().lower()
    user = _USERS_DB.get(email_clean)

    # For seamless dev/demo experience: allow demo logins or check password hash
    if not user:
        if "demo" in email_clean:
            user = {
                "id": f"u-demo-{uuid.uuid4().hex[:6]}",
                "name": email_clean.split("@")[0].capitalize(),
                "email": email_clean,
                "role": "Recruiter",
                "avatar": None,
                "password_hash": _hash_password(payload.password),
                "created_at": datetime.now(UTC).isoformat(),
            }
            _USERS_DB[email_clean] = user
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

    # Verify password if user exists
    if user.get("password_hash") and user["password_hash"] != _hash_password(payload.password):
        if not (
            "demo" in email_clean or email_clean in ["recruiter@hireflow.ai", "admin@hireflow.ai"]
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

    u_id = str(user["id"])
    u_email = str(user["email"])
    u_role = str(user.get("role") or "Recruiter")
    u_name = str(user.get("name") or email_clean.split("@")[0].capitalize())
    u_avatar = str(user.get("avatar")) if user.get("avatar") else None
    u_created = str(user.get("created_at") or datetime.now(UTC).isoformat())

    token = create_access_token(
        user_id=u_id,
        email=u_email,
        role=u_role,
    )

    return AuthResponse(
        token=token,
        token_type="bearer",
        user=UserResponse(
            id=u_id,
            name=u_name,
            email=u_email,
            role=u_role,
            avatar=u_avatar,
            created_at=u_created,
        ),
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    email: str | None = None,
) -> UserResponse:
    """Retrieve currently authenticated user via JWT Bearer token or email fallback."""
    # 1. Bearer JWT validation
    if credentials and credentials.credentials:
        payload = decode_access_token(credentials.credentials)
        if payload:
            user_email = str(payload.get("email") or "")
            user_id = str(payload.get("sub") or "")
            role = str(payload.get("role") or "Recruiter")

            if user_email and user_email.lower() in _USERS_DB:
                user = _USERS_DB[user_email.lower()]
                return UserResponse(
                    id=str(user["id"]),
                    name=str(user["name"]),
                    email=str(user["email"]),
                    role=str(user.get("role") or "Recruiter"),
                    avatar=str(user.get("avatar")) if user.get("avatar") else None,
                    created_at=str(user.get("created_at") or datetime.now(UTC).isoformat()),
                )

            return UserResponse(
                id=user_id or f"u-{uuid.uuid4().hex[:8]}",
                name=(user_email or "User").split("@")[0].capitalize(),
                email=user_email or "user@hireflow.ai",
                role=role,
                avatar=None,
                created_at=datetime.now(UTC).isoformat(),
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired authentication token.",
                headers={"WWW-Authenticate": "Bearer"},
            )

    # 2. Email query parameter fallback (dev / testing convenience)
    if email and email.strip().lower() in _USERS_DB:
        user = _USERS_DB[email.strip().lower()]
        return UserResponse(
            id=str(user["id"]),
            name=str(user["name"]),
            email=str(user["email"]),
            role=str(user.get("role") or "Recruiter"),
            avatar=str(user.get("avatar")) if user.get("avatar") else None,
            created_at=str(user.get("created_at") or datetime.now(UTC).isoformat()),
        )

    # 3. Default demo account fallback if available
    if _USERS_DB:
        user = next(iter(_USERS_DB.values()))
        return UserResponse(
            id=str(user["id"]),
            name=str(user["name"]),
            email=str(user["email"]),
            role=str(user.get("role") or "Recruiter"),
            avatar=str(user.get("avatar")) if user.get("avatar") else None,
            created_at=str(user.get("created_at") or datetime.now(UTC).isoformat()),
        )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated.",
        headers={"WWW-Authenticate": "Bearer"},
    )
