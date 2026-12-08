from datetime import date

from src.api.dependencies import PaginationDep
from src.exceptions import check_date_to_after_date_from
from src.schemas.hotels import Hotel, HotelAdd, HotelPATCH
from src.services.base import DBService


class HotelService(DBService):
    async def get_filtered_by_time(
            self,
            pagination: PaginationDep,
            date_from: date,
            date_to: date,
            title: str | None,
            location: str | None,
    ):
        per_page = pagination.per_page or 5

        check_date_to_after_date_from(date_from, date_to)

        hotels: list[Hotel] = await self.db.hotels.get_filtered_by_time(
            date_from=date_from,
            date_to=date_to,
            location=location,
            title=title,
            limit=per_page,
            offset=per_page * (pagination.page - 1),
        )
        return hotels

    async def get_hotels(self, hotel_id: int) -> Hotel:
        hotel: Hotel = await self._get_hotel_with_check(hotel_id)
        return hotel

    async def add_hotel(self, hotel_date: HotelAdd) -> Hotel:
        hotel: Hotel = await self.db.hotels.add(hotel_date)
        await self.db.commit()
        return hotel

    async def edit_hotel(self, hotel_date: HotelAdd, hotel_id: int):
        await self._get_hotel_with_check(hotel_id)
        await self.db.hotels.edit(hotel_date, id=hotel_id)
        await self.db.commit()

    async def partially_edit_hotel(self, hotel_id: int, hotel_date: HotelPATCH, ):
        await self._get_hotel_with_check(hotel_id)
        await self.db.hotels.edit(hotel_date, exclude_unset=True, id=hotel_id)
        await self.db.commit()

    async def delete_hotel(self,hotel_id: int):
        await self._get_hotel_with_check(hotel_id)
        await self.db.hotels.delete(id=hotel_id)
        await self.db.commit()



