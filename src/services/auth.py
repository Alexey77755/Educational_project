from datetime import datetime, timedelta

import bcrypt
import jwt
from dateutil.tz import UTC

from src.config import settings
from src.exceptions import (
    DecodeJwtError,
    IncorrectPasswordException,
    IncorrectTokenError,
    ObjectNotFoundException,
    UserAlreadyExistsError,
    UserNotFoundException,
    UserWithEmailNotRegisteredException,
)
from src.schemas.users import User, UserAdd, UserRequestAdd
from src.services.base import DBService


class AuthService(DBService):

    async def register_user(
            self,
            data: UserRequestAdd
    ) -> None:
        hashed_password = AuthService(self.db).get_password_hash(data.password)
        new_user_data = UserAdd(email=data.email, hashed_password=hashed_password)
        try:
            await self.db.users.add(new_user_data)

        except ObjectNotFoundException as e:
            raise UserAlreadyExistsError from e

        await self.db.commit()

    async def login_user(
            self,
            data: UserRequestAdd,
    ) -> str:
        try:
            user = await self.db.users.get_user_with_hashed_password(email=data.email)
        except ObjectNotFoundException:
            raise UserWithEmailNotRegisteredException

        if not self.verify_password(data.password, user.hashed_password):
            raise IncorrectPasswordException

        access_token: str = self.create_access_token({"user_id": user.id})
        return access_token

    async def get_me(
            self,
            user_id: int,
    ):
        try:
            user: User = await self.db.users.get_one_or_none(id=user_id)
        except ObjectNotFoundException as ex:
            raise UserNotFoundException from ex
        return user

    def create_access_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.now(UTC) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
        to_encode.update({"exp": expire})
        encoded_jwt: str = jwt.encode(
            to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
        )
        return encoded_jwt

    def get_password_hash(self, password: str) -> str:
        # bcrypt работает только с байтами
        pwd_bytes = password.encode("utf-8")
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(pwd_bytes, salt)
        return hashed.decode("utf-8")

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )

    def decode_jwt_token(self, token: str) -> dict:
        try:
            return jwt.decode(
                token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
            )
        except jwt.exceptions.DecodeError:
            print(token)
            raise DecodeJwtError

    def get_token(self, cookies: dict[str, str]) -> str:
        token = cookies.get("access_token", None)
        if not token:
            raise IncorrectTokenError
        return token
