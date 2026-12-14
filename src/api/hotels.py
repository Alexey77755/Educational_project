from datetime import date
from typing import Annotated

from fastapi import APIRouter, Body, HTTPException, Query
from fastapi.openapi.models import Example
from fastapi_cache.decorator import cache

from src.api.dependencies import DBDep, PaginationDep
from src.exceptions import (
    AllHotelsAreBookedException,
    HotelNotFoundHTTPException,
    ObjectNotFoundException, NoRoomsInDatabaseException,
)
from src.schemas.hotels import Hotel, HotelAdd, HotelPATCH
from src.services.hotels import HotelService

router = APIRouter(prefix="/hotels", tags=["Отели"])


@router.get("")
@cache(expire=10)
async def get_hotels(
        pagination: PaginationDep,
        db: DBDep,
        date_from: Annotated[date, Query()] = date(2026, 9, 15),
        date_to: Annotated[date, Query()] = date(2026, 9, 20),
        title: str | None = Query(None, description="Hotel name"),
        location: str | None = Query(None, description="Location"),
):
    try:
        hotels = await HotelService(db).get_filtered_by_time(
            pagination,
            date_from,
            date_to,
            title,
            location,
        )
    except NoRoomsInDatabaseException as ex:
        raise HTTPException(status_code=409, detail="Номера для данного отеля отсутствуют в базе данных") from ex
    except AllHotelsAreBookedException as ex:
        raise HTTPException(status_code=409, detail=ex.detail) from ex

    return {"status": "Ok", "data": hotels}


@router.get("/{hotel_id}")
@cache(expire=10)
async def get_hotel(hotel_id: int, db: DBDep):
    try:
        hotel: Hotel = await HotelService(db).get_hotels(hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException
    return hotel


BOOKING_EXAMPLES: dict[str, Example] = {
    "1": Example(
        summary="Сочи",
        value={
            "title": "Отель Сочи 5 звезд",
            "location": "У моря",
        },
    ),
    "2": Example(
        summary="Дубай",
        value={
            "title": "Отель Дубай",
            "location": "У фонтана",
        },
    ),
}


@router.post("")
async def create_hotel(
        db: DBDep,
        hotel_date: Annotated[
            HotelAdd,
            Body(openapi_examples=BOOKING_EXAMPLES),
        ],
):
    # ======================================
    # для дебага
    # print(add_hotel_stmt.compile( engine, compile_kwargs={"literal_binds": True}))
    # ========================
    hotel: Hotel = await HotelService(db).add_hotel(hotel_date)
    return {"status": "Ok", "data": hotel}


@router.put("/{hotel_id}")
async def edit_hotel(
        db: DBDep,
        hotel_id: int,
        hotel_date: HotelAdd,
):
    try:
        await HotelService(db).edit_hotel(hotel_date, hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException
    return {"status": "Ok"}


@router.patch(
    "/{hotel_id}",
    summary="Частичное обновление данных об отеле.",
    description="Частичное обновление",
)
async def partially_edit_hotel(
        db: DBDep,
        hotel_id: int,
        hotel_date: HotelPATCH,
):
    try:
        await HotelService(db).partially_edit_hotel(hotel_id, hotel_date)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException

    return {"status": "Ok"}


@router.delete("/{hotel_id}")
async def delete_hotel(db: DBDep, hotel_id: int):
    try:
        await HotelService(db).delete_hotel(hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException

    return {"status": "Ok"}
