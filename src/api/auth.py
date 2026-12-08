from fastapi import APIRouter, Response

from src.api.dependencies import DBDep, UserIdDeep
from src.exceptions import (
    IncorrectPasswordException,
    IncorrectPasswordHTTPException,
    UserAlreadyExistsError,
    UserAlreadyExistsHTTPException,
    UserNotFoundException,
    UserWithEmailNotRegisteredException,
    UserWithEmailNotRegisteredHTTPException,
)
from src.schemas.users import User, UserRequestAdd
from src.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["Авторизация и аутентификация"])


@router.post("/register")
async def register_user(
        data: UserRequestAdd,
        db: DBDep,
):
    try:
        await AuthService(db).register_user(data)

    except UserAlreadyExistsError:
        raise UserAlreadyExistsHTTPException

    await db.commit()
    return {"status": "Ok"}


@router.post("/login")
async def login_user(
        db: DBDep,
        data: UserRequestAdd,
        response: Response,
):
    try:
        access_token: str = await AuthService(db).login_user(data)
    except IncorrectPasswordException:
        raise IncorrectPasswordHTTPException
    except UserWithEmailNotRegisteredException:
        raise UserWithEmailNotRegisteredHTTPException

    response.set_cookie("access_token", access_token)
    return {"access_token": access_token}


@router.get("/me")
async def get_me(
        db: DBDep,
        user_id: UserIdDeep,
) -> User:
    try:
        user: User = await AuthService(db).get_me(user_id)
    except UserNotFoundException as ex:
        raise UserWithEmailNotRegisteredHTTPException from ex
    return user


@router.post("/logout")
async def logout_user(
        response: Response,
):
    response.delete_cookie("access_token")
    return {"status": "Ok"}
