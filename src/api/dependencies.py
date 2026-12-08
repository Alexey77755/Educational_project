from typing import Annotated

from fastapi import Depends, Query, Request
from pydantic import BaseModel

from src.database import async_session_maker
from src.exceptions import (
     DecodeJwtError,
    DecodeJwtHTTPException,
     IncorrectTokenError,
     IncorrectTokenJwtHTTPException,
)
from src.services.auth import AuthService
from src.utils.db_manager import DBManager


class PaginationParams(BaseModel):
    page: Annotated[int , Query(1, ge=1)]
    per_page: Annotated[int | None, Query(None, ge=1, lt=30)]


PaginationDep = Annotated[PaginationParams, Depends()]

async def get_db():
    async with DBManager(session_factory=async_session_maker) as db:
        yield db

DBDep = Annotated[DBManager, Depends(get_db)]

def get_token(
        db: DBDep,
        request: Request) -> str:
    try:
        token:str = AuthService(db).get_token(request.cookies)
    except IncorrectTokenError as ex:
        raise IncorrectTokenJwtHTTPException from ex
    return token



def get_current_user_id(db: DBDep,
                        token: str = Depends(get_token)) -> int:
    try:
        data = AuthService(db).decode_jwt_token(token)
    except DecodeJwtError as ex:
        raise DecodeJwtHTTPException from ex
    return data["user_id"]


UserIdDeep = Annotated[int, Depends(get_current_user_id)]






