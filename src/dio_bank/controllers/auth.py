from http import HTTPStatus

from flask import Blueprint
from flask_jwt_extended import create_access_token, jwt_required

from dio_bank.extensions import db
from dio_bank.models import User
from dio_bank.utils import get_current_user, get_payload, missing_fields, missing_fields_response

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.post("/login")
def login():
    data = get_payload()
    missing = missing_fields(data, ["username", "password"])
    if missing:
        return missing_fields_response(missing)

    user = db.session.execute(
        db.select(User).where(User.username == str(data["username"]).strip())
    ).scalar()
    if user is None or not user.check_password(str(data["password"])):
        return {"message": "Usuário ou senha inválidos."}, HTTPStatus.UNAUTHORIZED

    access_token = create_access_token(identity=str(user.id))
    return {"access_token": access_token, "user": user.to_dict()}


@bp.get("/me")
@jwt_required()
def me():
    return get_current_user().to_dict()
