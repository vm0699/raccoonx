from app.models.auth import UserProfile
from app.services.auth.base import AuthProvider


class SupabaseGoogleAuthProvider(AuthProvider):
    def local_login(self, display_name: str) -> UserProfile:
        raise NotImplementedError("Supabase Google auth is not implemented in MVP1.")

    def get_local_user(self) -> UserProfile:
        raise NotImplementedError("Supabase Google auth is not implemented in MVP1.")
