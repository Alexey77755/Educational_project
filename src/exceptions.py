from datetime import date
from typing import Any

from fastapi import HTTPException


class BookingsException(Exception):
    detail = "Неожиданная ошибка"

    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(self.detail,*args, **kwargs)



class ObjectNotFoundException(BookingsException):
    detail = "Объект не найден"

class ForeignKeyViolationException(BookingsException):
        detail = "Связанный объект не найден в базе данных"


class AllRoomsAreBookedException(BookingsException):
    detail = "Не осталось свободных номеров"

class UserAlreadyExistsError(BookingsException):
    detail = "Пользователь с таким Email существует"

class AllHotelsAreBookedException(BookingsException):
    detail = "Все отели забронированы на данные даты"


def check_date_to_after_date_from(date_from: date, date_to: date)-> None:
    if date_from >= date_to:
        raise HTTPException(status_code=400, detail="Дата въезда должна быть меньше даты выезда")

class MyHttpException(HTTPException):
    status_code = 500
    detail =None

    def __init__(self):
        super().__init__(status_code=self.status_code,detail=self.detail)

class HotelNotFoundHTTPException(MyHttpException):
    status_code = 404
    detail = "Отель не найден"

class RoomNotFoundHTTPException(MyHttpException):
    status_code = 404
    detail = "Номер не найден"