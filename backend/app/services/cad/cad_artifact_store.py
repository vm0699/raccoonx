from pathlib import Path

from app.core.paths import user_projects_root


class CadArtifactStore:
    def project_root(self, user_id: str, project_id: str) -> Path:
        return user_projects_root(user_id) / project_id

    def cad_root(self, user_id: str, project_id: str) -> Path:
        path = self.project_root(user_id, project_id) / "cad"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def plan_path(self, user_id: str, project_id: str) -> Path:
        return self.cad_root(user_id, project_id) / "plan.json"

    def script_path(self, user_id: str, project_id: str) -> Path:
        return self.cad_root(user_id, project_id) / "script.py"

    def fcstd_path(self, user_id: str, project_id: str) -> Path:
        return self.cad_root(user_id, project_id) / "model.FCStd"

    def step_path(self, user_id: str, project_id: str) -> Path:
        return self.cad_root(user_id, project_id) / "model.step"

    def stl_path(self, user_id: str, project_id: str) -> Path:
        return self.cad_root(user_id, project_id) / "model.stl"
