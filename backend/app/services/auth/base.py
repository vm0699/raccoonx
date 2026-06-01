from abc import ABC, abstractmethod

from app.models.auth import UserProfile


class AuthProvider(ABC):
    @abstractmethod
    def local_login(self, display_name: str) -> UserProfile:
        raise NotImplementedError

    @abstractmethod
    def get_local_user(self) -> UserProfile:
        raise NotImplementedError
