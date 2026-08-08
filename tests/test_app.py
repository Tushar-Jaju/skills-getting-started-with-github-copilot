from copy import deepcopy
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_activities():
    original_activities = deepcopy(activities)
    yield
    activities.clear()
    activities.update(original_activities)


def test_get_activities_returns_activity_list():
    response = client.get("/activities")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "Programming Class" in data
    assert data["Chess Club"]["description"] == "Learn strategies and compete in chess tournaments"


def test_signup_adds_participant():
    activity_name = "Chess Club"
    email = "newstudent@mergington.edu"

    response = client.post(
        f"/activities/{quote(activity_name)}/signup?email={quote(email)}"
    )

    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for {activity_name}"

    after_response = client.get("/activities")
    participants = after_response.json()[activity_name]["participants"]
    assert email in participants


def test_signup_duplicate_returns_400():
    activity_name = "Chess Club"
    existing_email = "michael@mergington.edu"

    response = client.post(
        f"/activities/{quote(activity_name)}/signup?email={quote(existing_email)}"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"


def test_remove_participant():
    activity_name = "Gym Class"
    email = "john@mergington.edu"

    response = client.delete(
        f"/activities/{quote(activity_name)}/participants?email={quote(email)}"
    )

    assert response.status_code == 200
    assert response.json()["message"] == f"Removed {email} from {activity_name}"

    after_response = client.get("/activities")
    participants = after_response.json()[activity_name]["participants"]
    assert email not in participants


def test_remove_nonexistent_participant_returns_404():
    activity_name = "Gym Class"
    email = "notfound@mergington.edu"

    response = client.delete(
        f"/activities/{quote(activity_name)}/participants?email={quote(email)}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"
