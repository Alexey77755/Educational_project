from fastapi import APIRouter
from fastapi_cache.decorator import cache

from src.api.dependencies import DBDep, UserIdDeep
from src.exceptions import (
    AllRoomsAreBookedException,
    AllRoomsAreBookedHTTPException,
    RoomNotFoundException,
    RoomNotFoundHTTPException,
)
from src.schemas.bookings import Booking, BookingAddRequest
from src.services.bookings import BookingsService

router = APIRouter(prefix="/bookings", tags=["Бронирования"])


@router.get("")
@cache(expire=10)
async def get_All_bookings(db: DBDep):
    bookings: list[Booking] = await  BookingsService(db).get_All_bookings()
    return bookings


@router.get("/me")
@cache(expire=10)
async def get_me_bookings(db: DBDep, user_id: UserIdDeep):
    bookings: list[Booking] = await  BookingsService(db).get_me_bookings(user_id)
    return bookings


@router.post("/")
async def create_booking(
        user_id: UserIdDeep,
        db: DBDep,
        booking_date: BookingAddRequest,
):
    try:
        booking:Booking = await BookingsService(db).create_booking(user_id, booking_date)
    except RoomNotFoundException:
        raise RoomNotFoundHTTPException
    except AllRoomsAreBookedException:
        raise AllRoomsAreBookedHTTPException

    return {"status": "Ok", "data": booking}
