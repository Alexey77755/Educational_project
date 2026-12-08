from src.exceptions import HotelNotFoundException, ObjectNotFoundException
from src.schemas.hotels import Hotel
from src.utils.db_manager import DBManager


class BaseService:
    pass


class DBService(BaseService):
    db: DBManager

    def __init__(self, db: DBManager) -> None:
        self.db = db

    async def _get_hotel_with_check(self, hotel_id: int) -> Hotel:
        try:
            hotel: Hotel = await self.db.hotels.get_one(id=hotel_id)
        except ObjectNotFoundException as ex:
            raise HotelNotFoundException from ex
        return hotel
