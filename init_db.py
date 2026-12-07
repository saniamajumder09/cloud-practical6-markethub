import hashlib

from app.database import Base, engine, SessionLocal
from app.models import Tenant


# Coursework test credentials.
# These are demonstration tokens, not production secrets.

TEST_TENANTS = [
    {
        "name": "Agency Alpha",
        "plan": "Free",
        "token": "alpha-test-token-2026"
    },
    {
        "name": "Agency Beta",
        "plan": "Pro",
        "token": "beta-test-token-2026"
    }
]


def hash_token(token: str) -> str:
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def initialise_database():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        for tenant_data in TEST_TENANTS:

            existing = db.query(Tenant).filter_by(
                name=tenant_data["name"]
            ).first()

            if existing:
                print(
                    f"{tenant_data['name']} already exists."
                )
                continue

            tenant = Tenant(
                name=tenant_data["name"],
                plan=tenant_data["plan"],
                token_hash=hash_token(
                    tenant_data["token"]
                )
            )

            db.add(tenant)

        db.commit()

        print("\nDatabase initialised successfully!")

        for tenant in db.query(Tenant).all():
            print(
                f"Tenant ID: {tenant.id} | "
                f"Name: {tenant.name} | "
                f"Plan: {tenant.plan}"
            )

    finally:
        db.close()


if __name__ == "__main__":
    initialise_database()
