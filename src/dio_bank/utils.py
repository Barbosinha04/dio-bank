from functools import wraps
from http import HTTPStatus

from flask import request
from flask_jwt_extended import get_jwt_identity

from dio_bank.extensions import db
from dio_bank.models import Role, User


def get_current_user() -> User:
    """Devolve o usuário dono do token JWT da requisição."""
    return db.get_or_404(User, int(get_jwt_identity()))


def requires_role(role_name: str):
    """Só deixa a rota rodar se o usuário logado tiver o perfil informado."""

    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            user = get_current_user()
            if user.role.name != role_name:
                return (
                    {"message": "Você não tem permissão para acessar este recurso."},
                    HTTPStatus.FORBIDDEN,
                )
            return f(*args, **kwargs)

        return wrapped

    return decorator


def get_payload() -> dict:
    """Corpo JSON da requisição (ou dict vazio se não vier nada)."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def is_blank(value) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def missing_fields(data: dict, fields: list[str]) -> list[str]:
    return [field for field in fields if is_blank(data.get(field))]


def missing_fields_response(missing: list[str]):
    return (
        {"message": f"Campos obrigatórios: {', '.join(missing)}."},
        HTTPStatus.BAD_REQUEST,
    )


def get_role(value) -> Role | None:
    try:
        return db.session.get(Role, int(value))
    except (TypeError, ValueError):
        return None
