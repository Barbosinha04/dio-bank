from flask import Blueprint
from flask_jwt_extended import jwt_required

from dio_bank.extensions import db
from dio_bank.models import Role

bp = Blueprint("role", __name__, url_prefix="/roles")


@bp.get("/")
@jwt_required()
def list_roles():
    roles = db.session.execute(db.select(Role).order_by(Role.id)).scalars()
    return {"roles": [role.to_dict() for role in roles]}
