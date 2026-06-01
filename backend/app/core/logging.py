from datetime import UTC, datetime

from app.core.paths import user_projects_root


def log_line(user_id: str, project_id: str, filename: str, message: str) -> None:
    log_path = user_projects_root(user_id) / project_id / "logs" / filename
    log_path.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(UTC).isoformat()
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(f"[{timestamp}] {message}\n")


def generation_log(user_id: str, project_id: str, message: str) -> None:
    log_line(user_id, project_id, "generation.log", message)


def error_log(user_id: str, project_id: str, message: str) -> None:
    log_line(user_id, project_id, "errors.log", message)
