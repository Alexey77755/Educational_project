from typing import Annotated

from fastapi import APIRouter
from fastapi.params import Body
from fastapi_cache.decorator import cache

from src.api.dependencies import DBDep
from src.schemas.facilities import Facility, FacilityAdd
from src.services.facilities import FacilitiesService

router = APIRouter(prefix="/facilities", tags=["Удобства"])


@router.get("")
@cache(expire=10)
async def get_All_facilities(db: DBDep)->list[Facility]:
    facilities:list[Facility] =await FacilitiesService(db).get_All_facilities()
    return facilities

@router.post("/")
async def create_facility(
    db: DBDep,
    facilities_date: Annotated[FacilityAdd, Body()],
):
    facility:Facility = await FacilitiesService(db).create_facility(facilities_date)
    return {"status": "Ok", "data": facility}
