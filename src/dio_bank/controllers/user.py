from http import HTTPStatus

from flask import Blueprint
from flask_jwt_extended import jwt_required

from dio_bank.extensions import db
from dio_bank.models import User
from dio_bank.utils import (
    get_current_user,
    get_payload,
    get_role,
    is_blank,
    missing_fields,
    missing_fields_response,
    requires_role,
)

bp = Blueprint("user", __name__, url_prefix="/users")

EDITABLE_FIELDS = ("username", "email", "password", "role_id")


def find_conflict(username=None, email=None, ignore_id=None) -> str | None:
    """Mensagem de erro se username ou email já pertencem a outro usuário."""
    checks = (
        (User.username, username, "Este username já está em uso."),
        (User.email, email, "Este email já está em uso."),
    )
    for column, value, message in checks:
        if value is None:
            continue
        query = db.select(User.id).where(column == value)
        if ignore_id is not None:
            query = query.where(User.id != ignore_id)
        if db.session.execute(query).first() is not None:
            return message
    return None


@bp.get("/")
@jwt_required()
@requires_role("admin")
def list_users():
    users = db.session.execute(db.select(User).order_by(User.id)).scalars()
    return {"users": [user.to_dict() for user in users]}


@bp.post("/")
@jwt_required()
@requires_role("admin")
def create_user():
    data = get_payload()
    missing = missing_fields(data, ["username", "email", "password", "role_id"])
    if missing:
        return missing_fields_response(missing)

    role = get_role(data["role_id"])
    if role is None:
        return {"message": "Perfil inválido."}, HTTPStatus.BAD_REQUEST

    username = str(data["username"]).strip()
    email = str(data["email"]).strip().lower()
    conflict = find_conflict(username=username, email=email)
    if conflict:
        return {"message": conflict}, HTTPStatus.CONFLICT

    user = User(username=username, email=email, role=role)
    user.set_password(str(data["password"]))
    db.session.add(user)
    db.session.commit()
    return {"message": "Usuário criado!", "user": user.to_dict()}, HTTPStatus.CREATED


@bp.get("/<int:user_id>")
@jwt_required()
def get_user(user_id):
    return db.get_or_404(User, user_id).to_dict()


@bp.patch("/<int:user_id>")
@jwt_required()
@requires_role("admin")
def update_user(user_id):
    user = db.get_or_404(User, user_id)
    data = {key: value for key, value in get_payload().items() if key in EDITABLE_FIELDS}
    if not data:
        return {"message": "Nenhum campo para atualizar."}, HTTPStatus.BAD_REQUEST

    blank = [field for field, value in data.items() if is_blank(value)]
    if blank:
        return {"message": f"Campos não podem ficar vazios: {', '.join(blank)}."}, HTTPStatus.BAD_REQUEST

    if "role_id" in data:
        role = get_role(data["role_id"])
        if role is None:
            return {"message": "Perfil inválido."}, HTTPStatus.BAD_REQUEST
        user.role = role

    username = str(data["username"]).strip() if "username" in data else None
    email = str(data["email"]).strip().lower() if "email" in data else None
    conflict = find_conflict(username=username, email=email, ignore_id=user.id)
    if conflict:
        return {"message": conflict}, HTTPStatus.CONFLICT

    if username is not None:
        user.username = username
    if email is not None:
        user.email = email
    if "password" in data:
        user.set_password(str(data["password"]))

    db.session.commit()
    return user.to_dict()


@bp.delete("/<int:user_id>")
@jwt_required()
@requires_role("admin")
def delete_user(user_id):
    user = db.get_or_404(User, user_id)
    if user.id == get_current_user().id:
        return {"message": "Você não pode excluir o próprio usuário."}, HTTPStatus.BAD_REQUEST

    db.session.delete(user)
    db.session.commit()
    return "", HTTPStatus.NO_CONTENT
