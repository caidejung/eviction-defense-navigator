from .database import get_db
from .seed import seed_issues


RESOURCES = [
    {
        "title": "California Courts - Tenant Eviction Guide",
        "description": "Overview of the eviction process for California tenants.",
        "state": "CA",
        "county": "",
        "category": "Court Guidance",
        "url": "https://selfhelp.courts.ca.gov/eviction-tenant",
        "publisher": "California Courts",
        "eligibility": "Public information for California tenants.",
        "issues": [
            "Eviction notice",
            "Nonpayment of rent",
            "Lease termination",
            "Court hearing",
        ],
    },
    {
        "title": "California Courts - Understanding Eviction Notices",
        "description": "Information about receiving and understanding eviction notices.",
        "state": "CA",
        "county": "",
        "category": "Court Guidance",
        "url": "https://selfhelp.courts.ca.gov/eviction-tenant/notice",
        "publisher": "California Courts",
        "eligibility": "Public information for California tenants.",
        "issues": [
            "Eviction notice",
            "Nonpayment of rent",
            "Lease violation",
            "Lease termination",
        ],
    },
    {
        "title": "California Courts - Responding to an Eviction",
        "description": "Instructions for preparing a response to an eviction lawsuit.",
        "state": "CA",
        "county": "",
        "category": "Court Forms",
        "url": "https://selfhelp.courts.ca.gov/eviction-tenant/respond",
        "publisher": "California Courts",
        "eligibility": "California tenants responding to eviction lawsuits.",
        "issues": [
            "Eviction notice",
            "Court hearing",
        ],
    },
    {
        "title": "California Courts - Eviction Defenses",
        "description": "Information about possible defenses in eviction cases.",
        "state": "CA",
        "county": "",
        "category": "Legal Information",
        "url": "https://selfhelp.courts.ca.gov/eviction-tenant/respond-defenses",
        "publisher": "California Courts",
        "eligibility": "Public information; individual circumstances determine applicability.",
        "issues": [
            "Eviction notice",
            "Landlord retaliation",
            "Housing discrimination",
            "Unsafe housing conditions",
        ],
    },
    {
        "title": "California Civil Rights Department - Housing",
        "description": "Housing discrimination protections and complaint information.",
        "state": "CA",
        "county": "",
        "category": "Civil Rights",
        "url": "https://calcivilrights.ca.gov/housing/",
        "publisher": "California Civil Rights Department",
        "eligibility": "Complaint eligibility depends on applicable law and circumstances.",
        "issues": [
            "Housing discrimination",
        ],
    },
    {
        "title": "California Courts - Security Deposit Guide",
        "description": "Information about rental security deposits and related disputes.",
        "state": "CA",
        "county": "",
        "category": "Legal Information",
        "url": "https://selfhelp.courts.ca.gov/guide-security-deposits-california?rdeLocaleAttr=en",
        "publisher": "California Courts",
        "eligibility": "Public information for California tenants.",
        "issues": [
            "Security deposit dispute",
        ],
    },
    {
        "title": "Santa Clara County - Eviction Resources",
        "description": "Local court information about unlawful detainer and eviction cases.",
        "state": "CA",
        "county": "Santa Clara",
        "category": "Court Guidance",
        "url": "https://santaclara.courts.ca.gov/self-help/self-help-topics/evictions-unlawful-detainers",
        "publisher": "Santa Clara County Superior Court",
        "eligibility": "Information for tenants and landlords with local court matters.",
        "issues": [
            "Eviction notice",
            "Court hearing",
            "Lease termination",
        ],
    },
    {
        "title": "Santa Clara County Court Self-Help Center",
        "description": "Court procedure information, form assistance, and referrals.",
        "state": "CA",
        "county": "Santa Clara",
        "category": "Court Assistance",
        "url": "https://santaclara.courts.ca.gov/self-help/self-help-centerflf-office",
        "publisher": "Santa Clara County Superior Court",
        "eligibility": "Contact the center to confirm available assistance and requirements.",
        "issues": [
            "Eviction notice",
            "Court hearing",
        ],
    },
    {
        "title": "Santa Clara County - Eviction Answer Workshop",
        "description": "Educational workshop about responding to an unlawful detainer complaint.",
        "state": "CA",
        "county": "Santa Clara",
        "category": "Court Workshop",
        "url": "https://santaclara.courts.ca.gov/self-help/self-help-topics/self-help-evictions/answer-unlawful-detainer-workshop",
        "publisher": "Santa Clara County Superior Court",
        "eligibility": "Public video; local form review is for Santa Clara County cases.",
        "issues": [
            "Eviction notice",
            "Court hearing",
        ],
    },
    {
        "title": "Law Foundation of Silicon Valley - Housing Program",
        "description": "Housing-related legal assistance, including eviction defense and discrimination matters.",
        "state": "CA",
        "county": "Santa Clara",
        "category": "Legal Aid",
        "url": "https://www.lawfoundation.org/housing",
        "publisher": "Law Foundation of Silicon Valley",
        "eligibility": "Low-income Santa Clara County residents; intake and case requirements apply.",
        "issues": [
            "Eviction notice",
            "Housing discrimination",
            "Court hearing",
        ],
    },
    {
        "title": "Destination Home - Housing Assistance",
        "description": "Referrals to homelessness prevention and housing support programs.",
        "state": "CA",
        "county": "Santa Clara",
        "category": "Housing Assistance",
        "url": "https://destinationhomesv.org/need-assistance/",
        "publisher": "Destination: Home",
        "eligibility": "Program-specific eligibility, financial need, and housing circumstances apply.",
        "issues": [
            "Rental assistance",
            "Nonpayment of rent",
            "Eviction notice",
        ],
    },
]


def seed_resources():
    seed_issues()

    with get_db() as db:
        for resource in RESOURCES:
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
                ON CONFLICT(url) DO UPDATE SET
                    title = excluded.title,
                    description = excluded.description,
                    state = excluded.state,
                    county = excluded.county,
                    category = excluded.category,
                    publisher = excluded.publisher,
                    eligibility = excluded.eligibility
                """,
                (
                    resource["title"],
                    resource["description"],
                    resource["state"],
                    resource["county"],
                    resource["category"],
                    resource["url"],
                    resource["publisher"],
                    resource["eligibility"],
                ),
            )

            resource_id = db.execute(
                "SELECT id FROM resources WHERE url = ?",
                (resource["url"],),
            ).fetchone()["id"]

            for issue_name in resource["issues"]:
                issue = db.execute(
                    "SELECT id FROM issues WHERE name = ?",
                    (issue_name,),
                ).fetchone()

                if issue is None:
                    raise ValueError(
                        f"Unknown legal issue: {issue_name}"
                    )

                db.execute(
                    """
                    INSERT OR IGNORE INTO resource_issues
                    (resource_id, issue_id)
                    VALUES (?, ?)
                    """,
                    (resource_id, issue["id"]),
                )


if __name__ == "__main__":
    seed_resources()
    print(f"Imported or updated {len(RESOURCES)} legal resources.")