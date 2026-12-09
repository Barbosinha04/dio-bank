import pytest

from dio_bank import create_app
from dio_bank.extensions import db
from dio_bank.models import Role, User

PASSWORD = "senha-teste"


@pytest.fixture
def app():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite://",  # banco em memória, isolado
            "JWT_SECRET_KEY": "chave-jwt-de-teste-com-pelo-menos-32-bytes",
        }
    )
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def roles(app):
    admin = Role(name="admin")
    normal = Role(name="normal")
    db.session.add_all([admin, normal])
    db.session.commit()
    return {"admin": admin, "normal": normal}


def make_user(username: str, role: Role) -> User:
    user = User(username=username, email=f"{username}@diobank.dev", role=role)
    user.set_password(PASSWORD)
    db.session.add(user)
    db.session.commit()
    return user


def auth_headers(client, username: str) -> dict:
    response = client.post("/auth/login", json={"username": username, "password": PASSWORD})
    return {"Authorization": f"Bearer {response.json['access_token']}"}


@pytest.fixture
def admin_user(roles):
    return make_user("john-doe", roles["admin"])


@pytest.fixture
def normal_user(roles):
    return make_user("jane-doe", roles["normal"])


@pytest.fixture
def admin_headers(client, admin_user):
    return auth_headers(client, admin_user.username)


@pytest.fixture
def normal_headers(client, normal_user):
    return auth_headers(client, normal_user.username)
