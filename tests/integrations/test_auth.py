from http import HTTPStatus

from tests.conftest import PASSWORD


def test_login_success(client, admin_user):
    response = client.post("/auth/login", json={"username": "john-doe", "password": PASSWORD})

    assert response.status_code == HTTPStatus.OK
    assert "access_token" in response.json
    assert response.json["user"]["username"] == "john-doe"


def test_login_wrong_password(client, admin_user):
    response = client.post("/auth/login", json={"username": "john-doe", "password": "errada"})

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json == {"message": "Usuário ou senha inválidos."}


def test_login_unknown_user(client, roles):
    response = client.post("/auth/login", json={"username": "ninguem", "password": "x"})

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_login_missing_fields(client):
    response = client.post("/auth/login", json={"username": "john-doe"})

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json == {"message": "Campos obrigatórios: password."}


def test_me_returns_logged_user(client, admin_user, admin_headers):
    response = client.get("/auth/me", headers=admin_headers)

    assert response.status_code == HTTPStatus.OK
    assert response.json == admin_user.to_dict()


def test_me_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json == {"message": "Token de acesso ausente."}


def test_me_with_invalid_token(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer token-falso"})

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json == {"message": "Token inválido."}
