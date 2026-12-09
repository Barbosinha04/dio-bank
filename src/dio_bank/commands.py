import click

from dio_bank.extensions import db
from dio_bank.models import Post, Role, User


def _get_or_create_role(name: str) -> Role:
    role = db.session.execute(db.select(Role).where(Role.name == name)).scalar()
    if role is None:
        role = Role(name=name)
        db.session.add(role)
    return role


@click.command("seed")
def seed_command():
    """Cria os perfis (admin e normal), o usuário admin e um post de boas-vindas."""
    admin_role = _get_or_create_role("admin")
    _get_or_create_role("normal")

    admin = db.session.execute(db.select(User).where(User.username == "admin")).scalar()
    if admin is None:
        admin = User(username="admin", email="admin@diobank.dev", role=admin_role)
        admin.set_password("admin")
        db.session.add(admin)

    if db.session.execute(db.select(Post.id)).first() is None:
        db.session.add(
            Post(
                title="Bem-vindo ao DIO Bank!",
                body="Este é o primeiro post. Edite ou apague à vontade.",
                author=admin,
            )
        )

    db.session.commit()
    click.echo("Perfis, usuário admin (admin/admin) e post inicial prontos.")
