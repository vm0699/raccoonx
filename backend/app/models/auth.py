from pydantic import BaseModel


class LocalLoginRequest(BaseModel):
    display_name: str = "Local Test User"


class UserProfile(BaseModel):
    id: str
    display_name: str
    auth_provider: str
    email: str | None = None
    created_at: str | None = None
    updated_at: str | None = None


class AuthResponse(BaseModel):
    user: UserProfile
