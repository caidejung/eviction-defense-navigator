from .database import get_db, init_db

ISSUES = [
    "Eviction notice",
    "Nonpayment of rent",
    "Lease violation",
    "Illegal lockout",
    "Landlord retaliation",
    "Housing discrimination",
    "Security deposit dispute",
    "Unsafe housing conditions",
    "Rent increase",
    "Lease termination",
    "Court hearing",
    "Rental assistance",
]


def seed_issues():
    init_db()

    with get_db() as db:
        db.executemany(
            "INSERT OR IGNORE INTO issues (name) VALUES (?)",
            [(name,) for name in ISSUES],
        )


if __name__ == "__main__":
    seed_issues()
    print(f"Ensured {len(ISSUES)} issue categories exist.")