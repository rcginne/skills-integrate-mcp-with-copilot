import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from app import app, activities  # noqa: E402


client = TestClient(app)


def test_public_signup_requires_teacher_login():
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 401


def test_public_unregister_requires_teacher_login():
    response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": "michael@mergington.edu"},
    )

    assert response.status_code == 401


def test_teacher_can_login_and_manage_participants():
    credentials = ("principal", "change-me")

    login_response = client.post("/login", auth=credentials)
    assert login_response.status_code == 200

    signup_response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "student@mergington.edu"},
        auth=credentials,
    )
    assert signup_response.status_code == 200
    assert "student@mergington.edu" in activities["Chess Club"]["participants"]

    unregister_response = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": "student@mergington.edu"},
        auth=credentials,
    )
    assert unregister_response.status_code == 200
    assert "student@mergington.edu" not in activities["Chess Club"]["participants"]
