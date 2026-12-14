from sqlalchemy import true

from src.exceptions import HotelNotFoundException, ObjectNotFoundException
from src.schemas.hotels import Hotel
from src.utils.db_manager import DBManager


class BaseService:
    pass


class DBService(BaseService):
    db: DBManager

    def __init__(self, db: DBManager) -> None:
        self.db = db

    async def get_hotel_with_check(self, hotel_id: int) -> Hotel:
        try:
            hotel: Hotel = await self.db.hotels.get_one(id=hotel_id)
        except ObjectNotFoundException as ex:
            raise HotelNotFoundException from ex
        return hotel

    async def get_and_validate_facilities(
             self, facilities_ids: list[int]
    ):

        requested_ids:set[int]  = set(facilities_ids)

        facilities:list[int] = await self.db.facilities.get_facilities(requested_ids)

        found_ids = {facility.id for facility in facilities}

        if len(found_ids) != len(requested_ids):
            missing_ids = requested_ids - found_ids
            raise ValueError(f"Удобства с ID {missing_ids} не найдены")



    async def get_facility_with_check(self, facilities_id: int) -> Hotel:
        try:
            hotel: Hotel = await self.db.hotels.get_one(id=hotel_id)
        except ObjectNotFoundException as ex:
            raise HotelNotFoundException from ex
        return hotel
