from src.services.auth import AuthService


def test_decode_and_encode_access_token(db):
    data = {"user_id": 1}
    jwt_token = AuthService(db).create_access_token(data)

    assert jwt_token
    assert isinstance(jwt_token, str)

    pyload = AuthService(db).decode_jwt_token(jwt_token)
    assert pyload
    assert pyload["user_id"] == data["user_id"]
