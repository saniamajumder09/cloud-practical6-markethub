
from pydantic import BaseModel, Field


class CampaignCreate(BaseModel):
    campaign_name: str = Field(
        min_length=1,
        max_length=150
    )

    platform: str = Field(
        min_length=1,
        max_length=50
    )

    objective: str = Field(
        min_length=1,
        max_length=250
    )


class CampaignResponse(BaseModel):
    id: int
    tenant_id: int
    campaign_name: str
    platform: str
    objective: str

    class Config:
        from_attributes = True
