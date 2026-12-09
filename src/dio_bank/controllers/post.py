from http import HTTPStatus

from flask import Blueprint
from flask_jwt_extended import jwt_required

from dio_bank.extensions import db
from dio_bank.models import Post, User
from dio_bank.utils import (
    get_current_user,
    get_payload,
    is_blank,
    missing_fields,
    missing_fields_response,
)

bp = Blueprint("post", __name__, url_prefix="/posts")

TITLE_MAX_LENGTH = 150


def can_edit(post: Post, user: User) -> bool:
    return post.author_id == user.id or user.role.name == "admin"


def forbidden():
    return (
        {"message": "Só o autor ou um admin pode alterar este post."},
        HTTPStatus.FORBIDDEN,
    )


def title_too_long(title: str):
    if len(title) > TITLE_MAX_LENGTH:
        return (
            {"message": f"O título pode ter no máximo {TITLE_MAX_LENGTH} caracteres."},
            HTTPStatus.BAD_REQUEST,
        )
    return None


@bp.get("/")
@jwt_required()
def list_posts():
    posts = db.session.execute(
        db.select(Post).order_by(Post.created.desc(), Post.id.desc())
    ).scalars()
    return {"posts": [post.to_dict() for post in posts]}


@bp.post("/")
@jwt_required()
def create_post():
    data = get_payload()
    missing = missing_fields(data, ["title", "body"])
    if missing:
        return missing_fields_response(missing)

    title = str(data["title"]).strip()
    if error := title_too_long(title):
        return error

    post = Post(title=title, body=str(data["body"]).strip(), author=get_current_user())
    db.session.add(post)
    db.session.commit()
    return {"message": "Post criado!", "post": post.to_dict()}, HTTPStatus.CREATED


@bp.get("/<int:post_id>")
@jwt_required()
def get_post(post_id):
    return db.get_or_404(Post, post_id).to_dict()


@bp.patch("/<int:post_id>")
@jwt_required()
def update_post(post_id):
    post = db.get_or_404(Post, post_id)
    if not can_edit(post, get_current_user()):
        return forbidden()

    data = {key: value for key, value in get_payload().items() if key in ("title", "body")}
    if not data:
        return {"message": "Nenhum campo para atualizar."}, HTTPStatus.BAD_REQUEST
    blank = [field for field, value in data.items() if is_blank(value)]
    if blank:
        return {"message": f"Campos não podem ficar vazios: {', '.join(blank)}."}, HTTPStatus.BAD_REQUEST

    if "title" in data:
        title = str(data["title"]).strip()
        if error := title_too_long(title):
            return error
        post.title = title
    if "body" in data:
        post.body = str(data["body"]).strip()

    db.session.commit()
    return post.to_dict()


@bp.delete("/<int:post_id>")
@jwt_required()
def delete_post(post_id):
    post = db.get_or_404(Post, post_id)
    if not can_edit(post, get_current_user()):
        return forbidden()

    db.session.delete(post)
    db.session.commit()
    return "", HTTPStatus.NO_CONTENT
