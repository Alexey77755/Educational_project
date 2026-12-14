from datetime import date
from typing import Any

from fastapi import HTTPException


class BookingsException(Exception):
    detail = "Неожиданная ошибка"

    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(self.detail,*args, **kwargs)



class ObjectNotFoundException(BookingsException):
    detail = "Объект не найден"

class RoomNotFoundException(ObjectNotFoundException):
    detail = "Номер не найден"

class NoRoomsInDatabaseException(ObjectNotFoundException):
    detail = "Номер не найден"

class FacilitiesNotFoundException(ObjectNotFoundException):
    detail = "Удобства не найдены"

class HotelNotFoundException(ObjectNotFoundException):
    detail = "Отель не найден"

class UserNotFoundException(ObjectNotFoundException):
    detail = "Пользователь не найден"

class ForeignKeyViolationException(BookingsException):
        detail = "Связанный объект не найден в базе данных"


class AllRoomsAreBookedException(BookingsException):
    detail = "Не осталось свободных номеров"

class UserAlreadyExistsError(BookingsException):
    detail = "Пользователь с таким Email существует"

class UserWithEmailNotRegisteredException(BookingsException):
    detail = "Пользователь с таким email не зарегестрирован"

class AllHotelsAreBookedException(BookingsException):
    detail = "Все отели забронированы на данные даты"

class DecodeJwtError (BookingsException):
    detail = "Не верный токен"

class IncorrectPasswordException(BookingsException):
    detail = "Пароль неверный"
class IncorrectTokenError (BookingsException):
    detail = "Вы не предоставили токен доступа"



def check_date_to_after_date_from(date_from: date, date_to: date)-> None:
    if date_from >= date_to:
        raise HTTPException(status_code=400, detail="Дата въезда должна быть меньше даты выезда")

class MyHttpException(HTTPException):
    status_code = 500
    detail ="Не обработанная ошибка"

    def __init__(self):
        super().__init__(status_code=self.status_code,detail=self.detail)

class HotelNotFoundHTTPException(MyHttpException):
    status_code = 404
    detail = "Отель не найден"

class RoomNotFoundHTTPException(MyHttpException):
    status_code = 404
    detail = "Номер не найден"

class DecodeJwtHTTPException(MyHttpException):
    status_code = 401
    detail = "Не верный токен"

class IncorrectTokenJwtHTTPException(MyHttpException):
    status_code = 401
    detail = "Вы не предоставили токен доступа"

class UserAlreadyExistsHTTPException(MyHttpException):
    status_code = 409
    detail = "Пользователь с таким Email существует"

class UserWithEmailNotRegisteredHTTPException(MyHttpException):
    status_code = 401
    detail = "Пользователь с таким email не зарегестрирован"

class IncorrectPasswordHTTPException(MyHttpException):
        status_code=401
        detail="Пароль неверный"
class AllRoomsAreBookedHTTPException(MyHttpException):
    status_code = 409
    detail = "Не осталось свободных номеров"

class FacilitiesNotFoundHTTPException(ObjectNotFoundException):
    status_code = 404
    detail  = "Удобства не найдены в базе данных"