from http import HTTPStatus

from sqlalchemy import func

from dio_bank.extensions import db
from dio_bank.models import User


def count_users() -> int:
    return db.session.execute(db.select(func.count(User.id))).scalar()


def test_get_user_success(client, admin_user, admin_headers):
    response = client.get(f"/users/{admin_user.id}", headers=admin_headers)

    assert response.status_code == HTTPStatus.OK
    assert response.json == {
        "id": admin_user.id,
        "username": "john-doe",
        "email": "john-doe@diobank.dev",
        "role": {"id": admin_user.role.id, "name": "admin"},
    }


def test_get_user_not_found(client, admin_headers):
    response = client.get("/users/999", headers=admin_headers)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json == {"message": "Recurso não encontrado."}


def test_list_users(client, admin_user, admin_headers):
    response = client.get("/users/", headers=admin_headers)

    assert response.status_code == HTTPStatus.OK
    assert response.json == {"users": [admin_user.to_dict()]}


def test_list_users_forbidden_for_normal_user(client, normal_headers):
    response = client.get("/users/", headers=normal_headers)

    assert response.status_code == HTTPStatus.FORBIDDEN


def test_create_user(client, roles, admin_headers):
    payload = {
        "username": "user2",
        "email": "User2@DioBank.dev",
        "password": "user2",
        "role_id": roles["normal"].id,
    }

    response = client.post("/users/", json=payload, headers=admin_headers)

    assert response.status_code == HTTPStatus.CREATED
    assert response.json["message"] == "Usuário criado!"
    assert response.json["user"]["email"] == "user2@diobank.dev"
    assert response.json["user"]["role"]["name"] == "normal"
    assert count_users() == 2


def test_create_user_missing_fields(client, admin_headers):
    response = client.post("/users/", json={"username": "x"}, headers=admin_headers)

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json == {"message": "Campos obrigatórios: email, password, role_id."}


def test_create_user_duplicated_username(client, roles, admin_headers):
    payload = {"username": "john-doe", "email": "novo@diobank.dev", "password": "x", "role_id": roles["normal"].id}

    response = client.post("/users/", json=payload, headers=admin_headers)

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json == {"message": "Este username já está em uso."}


def test_create_user_duplicated_email(client, roles, admin_headers):
    payload = {"username": "novo", "email": "john-doe@diobank.dev", "password": "x", "role_id": roles["normal"].id}

    response = client.post("/users/", json=payload, headers=admin_headers)

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json == {"message": "Este email já está em uso."}


def test_create_user_invalid_role(client, admin_headers):
    payload = {"username": "novo", "email": "novo@diobank.dev", "password": "x", "role_id": 999}

    response = client.post("/users/", json=payload, headers=admin_headers)

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json == {"message": "Perfil inválido."}


def test_update_user(client, roles, normal_user, admin_headers):
    response = client.patch(
        f"/users/{normal_user.id}",
        json={"username": "jane", "email": "jane@diobank.dev", "role_id": roles["admin"].id, "password": "nova"},
        headers=admin_headers,
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json["username"] == "jane"
    assert response.json["email"] == "jane@diobank.dev"
    assert response.json["role"]["name"] == "admin"
    assert normal_user.check_password("nova")


def test_update_user_conflict(client, admin_user, normal_user, admin_headers):
    response = client.patch(f"/users/{normal_user.id}", json={"username": "john-doe"}, headers=admin_headers)

    assert response.status_code == HTTPStatus.CONFLICT


def test_update_user_empty_payload(client, normal_user, admin_headers):
    response = client.patch(f"/users/{normal_user.id}", json={}, headers=admin_headers)

    assert response.status_code == HTTPStatus.BAD_REQUEST


def test_update_user_forbidden_for_normal_user(client, admin_user, normal_headers):
    response = client.patch(f"/users/{admin_user.id}", json={"username": "hack"}, headers=normal_headers)

    assert response.status_code == HTTPStatus.FORBIDDEN


def test_delete_user(client, normal_user, admin_headers):
    response = client.delete(f"/users/{normal_user.id}", headers=admin_headers)

    assert response.status_code == HTTPStatus.NO_CONTENT
    assert count_users() == 1


def test_delete_own_user_is_blocked(client, admin_user, admin_headers):
    response = client.delete(f"/users/{admin_user.id}", headers=admin_headers)

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert count_users() == 1


def test_list_roles(client, admin_headers):
    response = client.get("/roles/", headers=admin_headers)

    assert response.status_code == HTTPStatus.OK
    assert [role["name"] for role in response.json["roles"]] == ["admin", "normal"]
