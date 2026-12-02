from datetime import date
from typing import Annotated

from fastapi import APIRouter, Body, Query, HTTPException
from fastapi_cache.decorator import cache


from src.api.dependencies import DBDep
from src.exceptions import ForeignKeyViolationException, ObjectNotFoundException, check_date_to_after_date_from, \
    HotelNotFoundHTTPException, RoomNotFoundHTTPException
from src.schemas.facilities import RoomFacilityAdd
from src.schemas.hotels import Hotel
from src.schemas.rooms import RoomAdd, RoomAddRequest, RoomPatch, RoomPatchRequest, RoomWithRels

router = APIRouter(prefix="/hotels", tags=["Номера"])


@router.get("/{hotel_id}/Rooms")
@cache(expire=10)
async def get_rooms(
        db: DBDep,
        hotel_id: int,
        date_from: Annotated[date, Query(examples=["2026-09-15"])],
        date_to: Annotated[date, Query(examples=["2026-09-20"])],
):
    check_date_to_after_date_from(date_from, date_to)

    try:
        await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException

    return await db.rooms.get_filtered_by_time(
        hotel_id=hotel_id, date_from=date_from, date_to=date_to
    )


@router.get("/{hotel_id}/Rooms/{room_id}")
@cache(expire=10)
async def get_room(db: DBDep, hotel_id: int, room_id: int):

    try:
        await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException

    room: RoomWithRels = await db.rooms.get_one_or_none_with_rels(hotel_id=hotel_id, id=room_id)
    if not room:
        raise RoomNotFoundHTTPException
    return room


@router.post("/{hotel_id}/Rooms")
async def create_rooms(
        db: DBDep, hotel_id: int, room_date: Annotated[RoomAddRequest, Body()]
):
    data: RoomAdd = RoomAdd(hotel_id=hotel_id, **room_date.model_dump())

    # ======================================
    # для дебага
    # print(add_hotel_stmt.compile( engine, compile_kwargs={"literal_binds": True}))
    # ========================
    try:
        await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException
    try:
        room = await db.rooms.add(data)
    except ObjectNotFoundException:
        raise RoomNotFoundHTTPException

    rooms_facilities_data = [
        RoomFacilityAdd(room_id=room.id, facility_id=f_id) for f_id in room_date.facilities_ids
    ]
    await db.rooms_facilities.add_bulk(rooms_facilities_data)
    await db.commit()
    return {"status": "Ok", "data": room}


@router.put("/{hotel_id}/Rooms/{room_id}")
async def edit_rooms(
        db: DBDep,
        hotel_id: int,
        room_id: int,
        room_date: RoomAddRequest,
):
    try:
        await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException

    data = RoomAdd(hotel_id=hotel_id, **room_date.model_dump())
    try:
        await db.rooms.edit(data, hotel_id=hotel_id, id=room_id)

        await db.rooms_facilities.set_room_facilities(
            room_id, facilities_ids=room_date.facilities_ids
        )
        await db.commit()

    except ObjectNotFoundException:
        await db.rollback()
        raise RoomNotFoundHTTPException
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")

    return {"status": "Ok"}


@router.patch("/{hotel_id}/Rooms/{room_id}")
async def partially_edit_rooms(
        db: DBDep,
        hotel_id: int,
        room_id: int,
        room_date: RoomPatchRequest,
):
    try:
        await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException

    _room_data_dict = room_date.model_dump(exclude_unset=True)
    data = RoomPatch(hotel_id=hotel_id, **_room_data_dict)

    try:

        await db.rooms.edit(data, exclude_unset=True, hotel_id=hotel_id, id=room_id)

    except ObjectNotFoundException:
        await db.rollback()
        raise RoomNotFoundHTTPException

    except Exception:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")

    if "facilities_ids" in _room_data_dict:
        await db.rooms_facilities.set_room_facilities(
            room_id, facilities_ids=_room_data_dict["facilities_ids"]
        )

    await db.commit()

    return {"status": "Ok"}


@router.delete("/{hotel_id}/Rooms/{room_id}")
async def delete_rooms(
        db: DBDep,
        hotel_id: int,
        room_id: int,
):
    try:
        await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException
    try:
        await db.rooms.delete(hotel_id=hotel_id, id=room_id)
    except ObjectNotFoundException:
        raise RoomNotFoundHTTPException

    await db.commit()
    return {"status": "Ok"}
