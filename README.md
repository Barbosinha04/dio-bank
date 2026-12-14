<div align="center">

# ◆ DIO Bank

**API REST em Flask com JWT, perfis de acesso, CRUD de usuários e posts e um front-end em JavaScript puro.**

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?style=for-the-badge&logo=flask&logoColor=white)
![JWT](https://img.shields.io/badge/JWT-auth-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

[![tests](https://github.com/Barbosinha04/dio-bank/actions/workflows/tests.yml/badge.svg)](https://github.com/Barbosinha04/dio-bank/actions/workflows/tests.yml)
![Testes](https://img.shields.io/badge/testes-44-22c55e?style=flat-square)
![Migrations](https://img.shields.io/badge/migrations-Alembic-6BA81E?style=flat-square)

</div>

---

Projeto de estudo do curso de **Python Backend da DIO**: uma API REST em **Flask** com autenticação **JWT**, perfis de acesso (admin e normal), CRUD de usuários e de posts, banco versionado com **migrations** e um **front-end em JavaScript puro** servido pela própria aplicação.

## Funcionalidades

- 🔐 **Login com JWT**: senhas guardadas com hash (`werkzeug.security`)
- 👥 **Perfis de acesso**: o decorador `@requires_role("admin")` protege as rotas de administração
- 🧑‍💼 **Usuários**: criar, listar, editar (inclusive perfil e senha) e excluir. Username e email são únicos
- 📝 **Posts**: qualquer usuário logado publica; só o autor ou um admin edita ou exclui
- 🖥️ **Front-end**: tela de login, feed de posts e painel de usuários para admins
- ✅ **44 testes automatizados** (unidade + integração) rodando no GitHub Actions

## Tecnologias

| Camada | Ferramentas |
|---|---|
| Back-end | Python 3.12+, Flask 3, Flask-JWT-Extended |
| Banco de dados | SQLite, SQLAlchemy 2, Flask-SQLAlchemy, Flask-Migrate (Alembic) |
| Front-end | HTML, CSS e JavaScript puro (sem frameworks) |
| Testes | pytest, pytest-mock |

## Como rodar

```bash
# 1. Clonar e entrar na pasta
git clone https://github.com/Barbosinha04/dio-bank.git
cd dio-bank

# 2. Criar o ambiente virtual
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

# 3. Instalar o projeto (com as dependências de teste)
pip install -e ".[dev]"

# 4. Criar o banco e os dados iniciais
flask --app dio_bank db upgrade
flask --app dio_bank seed

# 5. Subir o servidor
flask --app dio_bank run
```

Abra **http://127.0.0.1:5000** e entre com `admin` / `admin`.

> O comando `seed` cria os perfis `admin` e `normal`, o usuário `admin` e um post de boas-vindas. Pode rodar mais de uma vez sem duplicar nada.

### Variáveis de ambiente (opcionais)

| Variável | Para que serve | Padrão |
|---|---|---|
| `SECRET_KEY` | chave do Flask | valor de desenvolvimento |
| `JWT_SECRET_KEY` | assina os tokens JWT | valor de desenvolvimento |
| `DATABASE_URL` | endereço do banco | SQLite na pasta `instance/` |

Em produção, **sempre** defina `SECRET_KEY` e `JWT_SECRET_KEY`.

## Rotas da API

Rotas com 🔒 exigem o header `Authorization: Bearer <token>`. Rotas com 👑 exigem perfil **admin**.

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/auth/login` | Faz login e devolve `access_token` |
| `GET` | `/auth/me` 🔒 | Dados do usuário logado |
| `GET` | `/users/` 🔒👑 | Lista usuários |
| `POST` | `/users/` 🔒👑 | Cria usuário |
| `GET` | `/users/<id>` 🔒 | Busca um usuário |
| `PATCH` | `/users/<id>` 🔒👑 | Edita username, email, senha ou perfil |
| `DELETE` | `/users/<id>` 🔒👑 | Exclui usuário e os posts dele (não pode excluir a si mesmo) |
| `GET` | `/roles/` 🔒 | Lista os perfis |
| `GET` | `/posts/` 🔒 | Lista posts (mais novos primeiro) |
| `POST` | `/posts/` 🔒 | Cria post |
| `GET` | `/posts/<id>` 🔒 | Busca um post |
| `PATCH` | `/posts/<id>` 🔒 | Edita post (autor ou admin) |
| `DELETE` | `/posts/<id>` 🔒 | Exclui post (autor ou admin) |

Os erros sempre voltam como JSON no formato `{"message": "..."}`, com o status certo: `400`, `401`, `403`, `404` ou `409`.

### Exemplo com `curl`

```bash
# login
curl -X POST http://127.0.0.1:5000/auth/login \
     -H "Content-Type: application/json" \
     -d '{"username": "admin", "password": "admin"}'

# criar um post usando o token recebido
curl -X POST http://127.0.0.1:5000/posts/ \
     -H "Authorization: Bearer SEU_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"title": "Olá", "body": "Meu primeiro post"}'
```

## Testes

```bash
pytest
```

Os testes de integração usam um banco SQLite **em memória**, criado e apagado a cada teste, então nunca mexem no seu banco local.

## Estrutura

```
dio-bank/
├── src/dio_bank/
│   ├── __init__.py        # create_app: configuração, blueprints e tratamento de erros
│   ├── extensions.py      # db, migrate e jwt
│   ├── models.py          # Role, User e Post
│   ├── utils.py           # requires_role e validações
│   ├── commands.py        # comando "flask seed"
│   ├── controllers/       # rotas: auth, user, role e post
│   └── static/            # front-end (index.html, style.css, app.js)
├── migrations/            # histórico do banco (Alembic)
└── tests/
    ├── unit/              # testes de funções isoladas (com mock)
    └── integrations/      # testes das rotas com o client do Flask
```
