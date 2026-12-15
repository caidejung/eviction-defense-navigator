import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app
from app.seed_resources import RESOURCES, seed_resources


@pytest.fixture
def seeded_db(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "resources_test.db",
    )

    seed_resources()


def test_resource_count(seeded_db):
    with database.get_db() as db:
        count = db.execute(
            "SELECT COUNT(*) FROM resources"
        ).fetchone()[0]

    assert count == len(RESOURCES)


def test_seed_prevents_duplicates(seeded_db):
    seed_resources()
    seed_resources()

    with database.get_db() as db:
        count = db.execute(
            "SELECT COUNT(*) FROM resources"
        ).fetchone()[0]

        duplicate_urls = db.execute(
            """
            SELECT url
            FROM resources
            GROUP BY url
            HAVING COUNT(*) > 1
            """
        ).fetchall()

    assert count == len(RESOURCES)
    assert len(duplicate_urls) == 0


def test_resource_issue_relationships(seeded_db):
    with database.get_db() as db:
        for resource in RESOURCES:
            rows = db.execute(
                """
                SELECT i.name
                FROM issues i
                JOIN resource_issues ri
                    ON i.id = ri.issue_id
                JOIN resources r
                    ON r.id = ri.resource_id
                WHERE r.url = ?
                """,
                (resource["url"],),
            ).fetchall()

            actual_issues = {row["name"] for row in rows}

            assert actual_issues == set(resource["issues"])


def test_seeded_resource_search(seeded_db):
    with TestClient(app) as client:
        response = client.get(
            "/api/resources",
            params={
                "state": "CA",
                "county": "Santa Clara",
            },
        )

        assert response.status_code == 200

        resources = response.json()

        assert len(resources) == len(RESOURCES)
        assert any(
            row["county"] == ""
            for row in resources
        )
        assert any(
            row["county"] == "Santa Clara"
            for row in resources
        )

        response = client.get(
            "/api/resources",
            params={
                "state": "CA",
                "county": "Alameda",
            },
        )

        assert response.status_code == 200
        assert len(response.json()) == 6
        assert all(
            row["county"] == ""
            for row in response.json()
        )