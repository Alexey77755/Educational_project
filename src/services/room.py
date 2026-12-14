from datetime import date
from typing import Any

from src.exceptions import (
    ObjectNotFoundException,
    RoomNotFoundException,
    RoomNotFoundHTTPException,
    check_date_to_after_date_from,
)
from src.schemas.facilities import RoomFacilityAdd
from src.schemas.rooms import (
    RoomAdd,
    RoomAddRequest,
    RoomPatch,
    RoomPatchRequest,
    RoomWithRels,
)
from src.services.base import DBService


class RoomService(DBService):
    async def get_filtered_by_time(
            self,
            hotel_id: int,
            date_from: date,
            date_to: date,
    ) -> list[RoomWithRels]:

        check_date_to_after_date_from(date_from, date_to)

        await self.get_hotel_with_check(hotel_id)

        rooms: list[RoomWithRels] = await self.db.rooms.get_filtered_by_time(
            hotel_id=hotel_id,
            date_from=date_from,
            date_to=date_to
        )
        return rooms

    async def get_room(self, hotel_id: int, room_id: int) -> RoomWithRels:
        await self.get_hotel_with_check(hotel_id)

        try:
            room: RoomWithRels = await self.db.rooms.get_one_with_rels(hotel_id=hotel_id, id=room_id)
        except ObjectNotFoundException as ex:
            raise RoomNotFoundException from ex
        return room

    async def create_room(self, hotel_id: int, room_data: RoomAddRequest):

        await self.get_hotel_with_check(hotel_id)
        data: RoomAdd = RoomAdd(hotel_id=hotel_id, **room_data.model_dump())
        try:
            room = await self.db.rooms.add(data)
        except ObjectNotFoundException as ex:
            raise RoomNotFoundException from ex

        if room_data.facilities_ids is None:
            return

        await self.get_and_validate_facilities(room_data.facilities_ids)

        rooms_facilities_data: list[RoomFacilityAdd] = [
            RoomFacilityAdd(room_id=room.id, facility_id=f_id) for f_id in room_data.facilities_ids
        ]
        await self.db.rooms_facilities.add_bulk(rooms_facilities_data)
        await self.db.commit()

    async def edit_room(
            self,
            hotel_id: int,
            room_id: int,
            room_date: RoomAddRequest,
    ):
        await self.get_hotel_with_check(hotel_id)

        data = RoomAdd(hotel_id=hotel_id, **room_date.model_dump())
        try:
            await self.db.rooms.edit(data, hotel_id=hotel_id, id=room_id)

        except ObjectNotFoundException:
            raise RoomNotFoundException

        await self.db.rooms_facilities.set_room_facilities(
            room_id, facilities_ids=room_date.facilities_ids
        )
        await self.db.commit()

    async def partially_edit_rooms(
            self,
            hotel_id: int,
            room_id: int,
            room_date: RoomPatchRequest,
    ):
        await self.get_hotel_with_check(hotel_id)

        _room_data_dict: dict[str, Any] = room_date.model_dump(exclude_unset=True)
        data = RoomPatch(hotel_id=hotel_id, **_room_data_dict)

        try:
            await self.db.rooms.edit(data, exclude_unset=True, hotel_id=hotel_id, id=room_id)
        except ObjectNotFoundException:
            raise RoomNotFoundException

        if "facilities_ids" in _room_data_dict:
            await self.db.rooms_facilities.set_room_facilities(
                room_id,
                facilities_ids=_room_data_dict["facilities_ids"]
            )

        await self.db.commit()

    async def delete_rooms(
            self,
            hotel_id: int,
            room_id: int,
    ):
        await self.get_hotel_with_check(hotel_id)
        try:
            await self.db.rooms.delete(hotel_id=hotel_id, id=room_id)
        except ObjectNotFoundException:
            raise RoomNotFoundHTTPException

        await self.db.commit()
