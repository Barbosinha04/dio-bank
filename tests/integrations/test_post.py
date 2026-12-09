from http import HTTPStatus

import pytest

from dio_bank.extensions import db
from dio_bank.models import Post


@pytest.fixture
def post_by_normal(normal_user):
    post = Post(title="Post da Jane", body="Conteúdo", author=normal_user)
    db.session.add(post)
    db.session.commit()
    return post


def test_create_post(client, normal_user, normal_headers):
    response = client.post("/posts/", json={"title": "  Olá  ", "body": "Primeiro post"}, headers=normal_headers)

    assert response.status_code == HTTPStatus.CREATED
    post = response.json["post"]
    assert post["title"] == "Olá"
    assert post["author"] == {"id": normal_user.id, "username": "jane-doe"}


def test_create_post_missing_fields(client, normal_headers):
    response = client.post("/posts/", json={"title": "Só título"}, headers=normal_headers)

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json == {"message": "Campos obrigatórios: body."}


def test_create_post_title_too_long(client, normal_headers):
    response = client.post("/posts/", json={"title": "x" * 151, "body": "b"}, headers=normal_headers)

    assert response.status_code == HTTPStatus.BAD_REQUEST


def test_create_post_requires_token(client):
    response = client.post("/posts/", json={"title": "t", "body": "b"})

    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_list_posts_newest_first(client, normal_headers):
    client.post("/posts/", json={"title": "primeiro", "body": "b"}, headers=normal_headers)
    client.post("/posts/", json={"title": "segundo", "body": "b"}, headers=normal_headers)

    response = client.get("/posts/", headers=normal_headers)

    assert response.status_code == HTTPStatus.OK
    assert [post["title"] for post in response.json["posts"]] == ["segundo", "primeiro"]


def test_get_post(client, post_by_normal, normal_headers):
    response = client.get(f"/posts/{post_by_normal.id}", headers=normal_headers)

    assert response.status_code == HTTPStatus.OK
    assert response.json["title"] == "Post da Jane"


def test_author_can_update_post(client, post_by_normal, normal_headers):
    response = client.patch(f"/posts/{post_by_normal.id}", json={"body": "Editado"}, headers=normal_headers)

    assert response.status_code == HTTPStatus.OK
    assert response.json["body"] == "Editado"
    assert response.json["title"] == "Post da Jane"


def test_other_user_cannot_update_post(client, roles, admin_user, post_by_normal):
    from tests.conftest import auth_headers, make_user

    make_user("outro", roles["normal"])
    headers = auth_headers(client, "outro")

    response = client.patch(f"/posts/{post_by_normal.id}", json={"title": "hack"}, headers=headers)

    assert response.status_code == HTTPStatus.FORBIDDEN


def test_admin_can_delete_any_post(client, post_by_normal, admin_headers):
    response = client.delete(f"/posts/{post_by_normal.id}", headers=admin_headers)

    assert response.status_code == HTTPStatus.NO_CONTENT
    assert db.session.get(Post, post_by_normal.id) is None


def test_deleting_user_deletes_their_posts(client, normal_user, post_by_normal, admin_headers):
    client.delete(f"/users/{normal_user.id}", headers=admin_headers)

    assert db.session.execute(db.select(Post)).first() is None
