from datetime import date
from typing import Annotated

from fastapi import APIRouter, Body, Query, HTTPException, status
from fastapi_cache.decorator import cache

from src.api.dependencies import DBDep
from src.exceptions import (
    HotelNotFoundException,
    HotelNotFoundHTTPException,
    RoomNotFoundException,
    RoomNotFoundHTTPException,
)
from src.schemas.rooms import RoomAddRequest, RoomPatchRequest, RoomWithRels
from src.services.room import RoomService

router = APIRouter(prefix="/hotels", tags=["Номера"])


@router.get("/{hotel_id}/Rooms")
@cache(expire=10)
async def get_rooms(
        db: DBDep,
        hotel_id: int,
        date_from: Annotated[date, Query(examples=["2026-09-15"])],
        date_to: Annotated[date, Query(examples=["2026-09-20"])],
):
    try:
        rooms: list[RoomWithRels] = await RoomService(db).get_filtered_by_time(hotel_id, date_from, date_to)
    except HotelNotFoundException:
        raise HotelNotFoundHTTPException
    return rooms


@router.get("/{hotel_id}/Rooms/{room_id}")
@cache(expire=10)
async def get_room(db: DBDep, hotel_id: int, room_id: int) -> RoomWithRels:
    try:
        room: RoomWithRels = await RoomService(db).get_room(hotel_id, room_id)
    except RoomNotFoundException:
        raise RoomNotFoundHTTPException
    except HotelNotFoundException:
        raise HotelNotFoundHTTPException
    return room


@router.post("/{hotel_id}/Rooms")
async def create_rooms(
        db: DBDep, hotel_id: int, room_date: Annotated[RoomAddRequest, Body()]
):
    try:
        room = await RoomService(db).create_room(hotel_id, room_date)
    except HotelNotFoundException:
        raise HotelNotFoundHTTPException
    except RoomNotFoundException:
        raise RoomNotFoundHTTPException
    except ValueError as ex:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(ex),
        )
    return {"status": "Ok", "data": room}



@router.put("/{hotel_id}/Rooms/{room_id}")
async def edit_room(
        db: DBDep,
        hotel_id: int,
        room_id: int,
        room_date: RoomAddRequest,
):
    try:
        await RoomService(db).edit_room(hotel_id, room_id, room_date)
    except HotelNotFoundException:
        raise HotelNotFoundHTTPException
    except RoomNotFoundException:
        raise RoomNotFoundHTTPException

    return {"status": "Ok"}


@router.patch("/{hotel_id}/Rooms/{room_id}")
async def partially_edit_rooms(
        db: DBDep,
        hotel_id: int,
        room_id: int,
        room_date: RoomPatchRequest,
):
    try:
        await RoomService(db).partially_edit_rooms(hotel_id, room_id, room_date)
    except HotelNotFoundException:
        raise HotelNotFoundHTTPException
    except RoomNotFoundException:
        raise RoomNotFoundHTTPException

    return {"status": "Ok"}


@router.delete("/{hotel_id}/Rooms/{room_id}")
async def delete_rooms(
        db: DBDep,
        hotel_id: int,
        room_id: int,
):
    try:
        await RoomService(db).delete_rooms(hotel_id, room_id)
    except HotelNotFoundException:
        raise HotelNotFoundHTTPException
    except RoomNotFoundException:
        raise RoomNotFoundHTTPException

    return {"status": "Ok"}
