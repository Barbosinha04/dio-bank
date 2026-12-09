import os
from datetime import timedelta
from http import HTTPStatus

from flask import Flask
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException

from dio_bank.extensions import db, jwt, migrate

ERROR_MESSAGES = {
    HTTPStatus.NOT_FOUND: "Recurso não encontrado.",
    HTTPStatus.METHOD_NOT_ALLOWED: "Método não permitido.",
}


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    app.config.from_mapping(
        # Em produção, defina essas variáveis de ambiente.
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key-troque-em-producao-1234"),
        JWT_SECRET_KEY=os.environ.get(
            "JWT_SECRET_KEY", "dev-jwt-secret-key-troque-em-producao-1234"
        ),
        JWT_ACCESS_TOKEN_EXPIRES=timedelta(hours=1),
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            "DATABASE_URL",
            f"sqlite:///{os.path.join(app.instance_path, 'dio_bank.sqlite')}",
        ),
    )

    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.from_mapping(test_config)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    from dio_bank import models  # noqa: F401  (registra os models no metadata)
    from dio_bank.commands import seed_command
    from dio_bank.controllers import auth, post, role, user

    app.cli.add_command(seed_command)
    app.register_blueprint(auth.bp)
    app.register_blueprint(user.bp)
    app.register_blueprint(role.bp)
    app.register_blueprint(post.bp)

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        message = ERROR_MESSAGES.get(error.code, error.description)
        return {"message": message}, error.code

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(_error: IntegrityError):
        db.session.rollback()
        return {"message": "Conflito com dados já cadastrados."}, HTTPStatus.CONFLICT

    return app
