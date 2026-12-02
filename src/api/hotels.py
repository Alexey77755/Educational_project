from datetime import date
from typing import Annotated

from fastapi import APIRouter, Body, Query, HTTPException
from fastapi.openapi.models import Example
from fastapi_cache.decorator import cache

from src.exceptions import ObjectNotFoundException, AllHotelsAreBookedException
from src.api.dependencies import DBDep, PaginationDep
from src.exceptions import check_date_to_after_date_from, HotelNotFoundHTTPException
from src.schemas.hotels import HotelAdd, HotelPATCH, Hotel

router = APIRouter(prefix="/hotels", tags=["Отели"])


@router.get("")
@cache(expire=10)
async def get_hotels(
        pagination: PaginationDep,
        db: DBDep,
        date_from: Annotated[date, Query()] = "2026-09-15",
        date_to: Annotated[date, Query()] = "2026-09-20",
        title: str | None = Query(None, description="Hotel name"),
        location: str | None = Query(None, description="Location"),
):
    per_page = pagination.per_page or 5

    check_date_to_after_date_from(date_from, date_to)

    try:
        hotels: list[Hotel] = await db.hotels.get_filtered_by_time(
            date_from=date_from,
            date_to=date_to,
            location=location,
            title=title,
            limit=per_page,
            offset=per_page * (pagination.page - 1),
        )
    except AllHotelsAreBookedException as ex:
        raise HTTPException(status_code=409, detail=ex.detail)
    return hotels


@router.get("/{hotel_id}")
@cache(expire=10)
async def get_hotel(hotel_id: int, db: DBDep):
    try:
        hotel: Hotel = await db.hotels.get_one(id=hotel_id)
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
    hotel = await db.hotels.add(hotel_date)
    await db.commit()
    return {"status": "Ok", "data": hotel}


@router.put("/{hotel_id}")
async def edit_hotel(
        db: DBDep,
        hotel_id: int,
        hotel_date: HotelAdd,
):
    try:
        hotel: Hotel = await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException
    await db.hotels.edit(hotel_date, id=hotel_id)
    await db.commit()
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
        hotel: Hotel = await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException
    await db.hotels.edit(hotel_date, exclude_unset=True, id=hotel_id)
    await db.commit()

    return {"status": "Ok"}


@router.delete("/{hotel_id}")
async def delete_hotel(db: DBDep, hotel_id: int):
    try:
        hotel: Hotel = await db.hotels.get_one(id=hotel_id)
    except ObjectNotFoundException:
        raise HotelNotFoundHTTPException
    await db.hotels.delete(id=hotel_id)
    await db.commit()
    return {"status": "Ok"}
