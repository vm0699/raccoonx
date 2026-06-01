from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    client = TestClient(app)
    checks = [
        ("health", client.get("/health")),
        ("templates", client.get("/templates")),
        ("diagnostics", client.get("/diagnostics/app", params={"user_id": "local-test-user"})),
        ("local-login", client.post("/auth/local-login", json={})),
        ("projects", client.get("/projects", params={"user_id": "local-test-user"})),
    ]
    failed = False
    for name, response in checks:
        ok = 200 <= response.status_code < 300
        print(f"{name}: {response.status_code}")
        failed = failed or not ok
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
