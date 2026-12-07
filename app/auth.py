
import hashlib

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Tenant


security = HTTPBearer()


def hash_token(token: str) -> str:
    """Convert an API token into its SHA-256 hash."""
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def get_current_tenant(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Authenticate the API token and identify its tenant.

    The tenant identity comes from the database lookup,
    not from a tenant ID supplied in the API request.
    """

    provided_token = credentials.credentials
    token_hash = hash_token(provided_token)

    tenant = db.query(Tenant).filter(
        Tenant.token_hash == token_hash
    ).first()

    if tenant is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return tenant
