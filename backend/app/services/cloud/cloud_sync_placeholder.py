from app.core.errors import ApiError


class CloudSyncPlaceholder:
    def sync(self) -> None:
        raise ApiError(
            "CLOUD_SYNC_NOT_IMPLEMENTED_IN_MVP1",
            "Cloud sync is a future integration and is not implemented in MVP1.",
            501,
        )
