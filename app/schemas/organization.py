from pydantic import BaseModel

from app.schemas.activity import ActivityOut
from app.schemas.building import BuildingOut


class OrganizationShortOut(BaseModel):
    id: int
    name: str
    building: BuildingOut
    activities: list[ActivityOut]


class OrganizationDetailOut(BaseModel):
    id: int
    name: str
    building: BuildingOut
    phones: list[str]
    activities: list[ActivityOut]
