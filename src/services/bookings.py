from src.exceptions import (
    AllRoomsAreBookedException,
    ObjectNotFoundException,
    RoomNotFoundException,
)
from src.schemas.bookings import Booking, BookingAdd, BookingAddRequest
from src.services.base import DBService


class BookingsService(DBService):

    async def get_All_bookings(self):
        bookings: list[Booking] = await self.db.bookings.get_all()
        return bookings

    async def get_me_bookings(self, user_id: int):
        bookings: list[Booking] = await self.db.bookings.get_filtered(user_id=user_id)
        return bookings

    async def create_booking(
            self,
            user_id: int,
            booking_date: BookingAddRequest,
    ):
        try:
            room = await self.db.rooms.get_one(id=booking_date.room_id)
        except ObjectNotFoundException:
            raise RoomNotFoundException

        room_price: int = room.price
        _booking_data = BookingAdd(
            user_id=user_id, price=room_price, **booking_date.model_dump()
        )
        try:
            booking: Booking = await self.db.bookings.add_booking(_booking_data, hotel_id=room.hotel_id)
        except ObjectNotFoundException as ex:
            raise AllRoomsAreBookedException from ex
        await self.db.commit()
        return booking
