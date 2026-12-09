from http import HTTPStatus

from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
migrate = Migrate()
jwt = JWTManager()


# Respostas de erro do JWT no mesmo formato do resto da API: {"message": ...}
@jwt.unauthorized_loader
def missing_token(_reason):
    return {"message": "Token de acesso ausente."}, HTTPStatus.UNAUTHORIZED


@jwt.invalid_token_loader
def invalid_token(_reason):
    return {"message": "Token inválido."}, HTTPStatus.UNAUTHORIZED


@jwt.expired_token_loader
def expired_token(_header, _payload):
    return {"message": "Sessão expirada. Faça login novamente."}, HTTPStatus.UNAUTHORIZED
