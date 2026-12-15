import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "jurisdictions.db",
    )

    database.init_db()

    locations = [
        ("CA", "Santa Clara"),
        ("CA", "Santa Clara"),
        ("CA", "Alameda"),
        ("CA", ""),
        ("NV", "Clark"),
        ("NY", ""),
    ]

    with database.get_db() as db:
        for index, (state, county) in enumerate(locations):
            db.execute(
                """
                INSERT INTO resources (
                    title,
                    description,
                    state,
                    county,
                    category,
                    url,
                    publisher,
                    eligibility
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"Test resource {index}",
                    "Test only",
                    state,
                    county,
                    "Test",
                    f"https://example.invalid/{index}",
                    "Test publisher",
                    "Test only",
                ),
            )

    with TestClient(app) as test_client:
        yield test_client


def test_states(client):
    response = client.get(
        "/api/jurisdictions/states"
    )

    assert response.status_code == 200
    assert response.json() == ["CA", "NV", "NY"]


def test_counties(client):
    response = client.get(
        "/api/jurisdictions/counties",
        params={"state": "CA"},
    )

    assert response.status_code == 200
    assert response.json() == [
        "Alameda",
        "Santa Clara",
    ]


def test_counties_case_insensitive(client):
    response = client.get(
        "/api/jurisdictions/counties",
        params={"state": "nv"},
    )

    assert response.status_code == 200
    assert response.json() == ["Clark"]


def test_statewide_only(client):
    response = client.get(
        "/api/jurisdictions/counties",
        params={"state": "NY"},
    )

    assert response.status_code == 200
    assert response.json() == []


def test_unsupported_state(client):
    response = client.get(
        "/api/jurisdictions/counties",
        params={"state": "TX"},
    )

    assert response.status_code == 200
    assert response.json() == []


def test_invalid_state(client):
    for params in ({}, {"state": "California"}):
        response = client.get(
            "/api/jurisdictions/counties",
            params=params,
        )

        assert response.status_code == 422