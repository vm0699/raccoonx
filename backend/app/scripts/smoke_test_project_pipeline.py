from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    client = TestClient(app)
    user_id = "local-test-user"
    login = client.post("/auth/local-login", json={})
    print("login:", login.status_code)
    created = client.post(
        "/projects",
        json={"user_id": user_id, "name": "Phase 12 Smoke Project", "source": "smoke_test"},
    )
    print("create_project:", created.status_code)
    project_id = created.json()["project"]["id"]
    prompt = client.post(
        f"/projects/{project_id}/prompt",
        json={"user_id": user_id, "prompt": "Create a simple L-bracket.", "source": "text", "template_id": None},
    )
    print("save_prompt:", prompt.status_code)
    health = client.get(f"/project-health/projects/{project_id}", params={"user_id": user_id})
    print("project_health:", health.status_code, health.json().get("status"))
    logs = client.get(f"/logs/projects/{project_id}", params={"user_id": user_id, "kind": "generation", "tail": 20})
    print("logs:", logs.status_code, logs.json().get("line_count"))
    learning = client.get(f"/learning/projects/{project_id}/status", params={"user_id": user_id})
    print("learning_status:", learning.status_code)
    if not all(200 <= response.status_code < 300 for response in [login, created, prompt, health, logs, learning]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
