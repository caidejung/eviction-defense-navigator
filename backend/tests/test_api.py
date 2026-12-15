import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app
from app.seed import ISSUES, seed_issues


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test.db"
    )

    seed_issues()
    seed_issues()

    with database.get_db() as db:
        issue_id = db.execute(
            "SELECT id FROM issues WHERE name = ?",
            ("Eviction notice",)
        ).fetchone()["id"]

        for title, state, county, slug in [
            ("Local test resource", "CA", "Santa Clara", "local"),
            ("Statewide test resource", "CA", "", "statewide"),
            ("Other county resource", "CA", "Alameda", "other-county"),
            ("Other state resource", "NV", "", "other-state"),
            ("Unrelated test resource", "CA", "Santa Clara", "unrelated"),
        ]:
            cursor = db.execute(
                """
                INSERT INTO resources
                (
                    title, description, state, county,
                    category, url, publisher, eligibility
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    "Test only",
                    state,
                    county,
                    "test",
                    f"https://example.invalid/{slug}",
                    "Test publisher",
                    "Test only",
                ),
            )

            if slug != "unrelated":
                db.execute(
                    """
                    INSERT INTO resource_issues
                    (resource_id, issue_id)
                    VALUES (?, ?)
                    """,
                    (cursor.lastrowid, issue_id),
                )

    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_issues(client):
    response = client.get("/api/issues")

    assert response.status_code == 200
    assert len(response.json()) == len(ISSUES)


def test_state_filter(client):
    response = client.get(
        "/api/resources",
        params={"state": "ca"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 4
    assert all(
        row["state"] == "CA"
        for row in response.json()
    )


def test_county_and_issue_filter(client):
    issue_id = next(
        row["id"]
        for row in client.get("/api/issues").json()
        if row["name"] == "Eviction notice"
    )

    response = client.get(
        "/api/resources",
        params={
            "state": "CA",
            "county": "Santa Clara",
            "issue_id": issue_id,
        },
    )

    assert response.status_code == 200
    assert {row["title"] for row in response.json()} == {
        "Local test resource",
        "Statewide test resource",
    }


def test_no_matches(client):
    response = client.get(
        "/api/resources",
        params={"state": "NY"}
    )

    assert response.status_code == 200
    assert response.json() == []


def test_missing_state(client):
    response = client.get("/api/resources")

    assert response.status_code == 422