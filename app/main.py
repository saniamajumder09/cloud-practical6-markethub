
from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Campaign, Tenant
from app.auth import get_current_tenant
from app.schemas import CampaignCreate, CampaignResponse


app = FastAPI(
    title="MarketHub SaaS",
    description="Multi-Tenant Marketing Campaign Management Platform",
    version="1.0.0"
)


# Campaign limits for each subscription plan
PLAN_LIMITS = {
    "Free": 3,
    "Pro": 10
}


@app.get("/")
def home():
    return {
        "message": "Welcome to MarketHub SaaS",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/api/campaigns")
def list_campaigns(
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(get_current_tenant)
):
    campaigns = db.query(Campaign).filter(
        Campaign.tenant_id == tenant.id
    ).all()

    return {
        "tenant": tenant.name,
        "plan": tenant.plan,
        "campaign_count": len(campaigns),
        "campaigns": campaigns
    }


@app.post(
    "/api/campaigns",
    response_model=CampaignResponse,
    status_code=status.HTTP_201_CREATED
)
def create_campaign(
    campaign_data: CampaignCreate,
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(get_current_tenant)
):

    limit = PLAN_LIMITS.get(tenant.plan)

    if limit is None:
        raise HTTPException(
            status_code=500,
            detail="Unknown subscription plan"
        )

    current_count = db.query(Campaign).filter(
        Campaign.tenant_id == tenant.id
    ).count()

    if current_count >= limit:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=(
                f"Campaign limit reached. "
                f"{tenant.plan} plan allows {limit} campaigns."
            )
        )

    new_campaign = Campaign(
        tenant_id=tenant.id,
        campaign_name=campaign_data.campaign_name,
        platform=campaign_data.platform,
        objective=campaign_data.objective
    )

    db.add(new_campaign)
    db.commit()
    db.refresh(new_campaign)

    return new_campaign


@app.get(
    "/api/campaigns/{campaign_id}",
    response_model=CampaignResponse
)
def get_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    tenant: Tenant = Depends(get_current_tenant)
):

    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id,
        Campaign.tenant_id == tenant.id
    ).first()

    if campaign is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found"
        )

    return campaign
