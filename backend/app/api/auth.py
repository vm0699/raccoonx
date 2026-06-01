from fastapi import APIRouter

from app.models.auth import AuthResponse, LocalLoginRequest
from app.services.auth.local_auth import LocalAuthProvider

router = APIRouter(prefix="/auth", tags=["auth"])
auth_provider = LocalAuthProvider()


@router.post("/local-login", response_model=AuthResponse)
def local_login(request: LocalLoginRequest | None = None) -> AuthResponse:
    display_name = request.display_name if request else "Local Test User"
    return AuthResponse(user=auth_provider.local_login(display_name))


@router.get("/local-user", response_model=AuthResponse)
def local_user() -> AuthResponse:
    return AuthResponse(user=auth_provider.get_local_user())
