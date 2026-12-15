from contextlib import asynccontextmanager

from fastapi import FastAPI, Query

from .database import get_db, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Eviction Defense Navigator API",
    description="Jurisdiction-based tenant resource discovery",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/")
def root():
    return {"message": "Eviction Defense Navigator API"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.get("/api/issues")
def get_issues():
    with get_db() as db:
        rows = db.execute(
            "SELECT id, name FROM issues ORDER BY name"
        ).fetchall()

    return [dict(row) for row in rows]


@app.get("/api/resources")
def get_resources(
    state: str = Query(min_length=2, max_length=2),
    county: str | None = None,
    issue_id: int | None = Query(default=None, ge=1),
):
    sql = "SELECT r.* FROM resources r WHERE r.state = ? COLLATE NOCASE"
    params = [state.strip()]

    if county and county.strip():
        sql += " AND (r.county = ? COLLATE NOCASE OR r.county = '')"
        params.append(county.strip())

    if issue_id is not None:
        sql += """
            AND EXISTS (
                SELECT 1 FROM resource_issues ri
                WHERE ri.resource_id = r.id
                AND ri.issue_id = ?
            )
        """
        params.append(issue_id)

    sql += " ORDER BY r.title, r.id"

    with get_db() as db:
        rows = db.execute(sql, params).fetchall()

    return [dict(row) for row in rows]



@app.get("/api/jurisdictions/states")
def get_states() -> list[str]:
    with get_db() as db:
        rows = db.execute(
            """
            SELECT DISTINCT state
            FROM resources
            WHERE TRIM(state) <> ''
            ORDER BY state
            """
        ).fetchall()

    return [row["state"] for row in rows]

@app.get("/api/jurisdictions/counties")
def get_counties(
    state: str = Query(min_length=2, max_length=2),
) -> list[str]:
    with get_db() as db:
        rows = db.execute(
            """
            SELECT DISTINCT county
            FROM resources
            WHERE state = ? COLLATE NOCASE
              AND TRIM(county) <> ''
            ORDER BY county
            """,
            (state,),
        ).fetchall()

    return [row["county"] for row in rows]