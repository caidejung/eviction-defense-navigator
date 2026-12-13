CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    state TEXT NOT NULL,
    county TEXT NOT NULL DEFAULT '',
    category TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    publisher TEXT NOT NULL,
    eligibility TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS resource_issues (
    resource_id INTEGER NOT NULL,
    issue_id INTEGER NOT NULL,
    PRIMARY KEY (resource_id, issue_id),
    FOREIGN KEY (resource_id) REFERENCES resources(id),
    FOREIGN KEY (issue_id) REFERENCES issues(id)
);

CREATE INDEX IF NOT EXISTS idx_jurisdiction
ON resources(state, county);

CREATE INDEX IF NOT EXISTS idx_issue
ON resource_issues(issue_id);