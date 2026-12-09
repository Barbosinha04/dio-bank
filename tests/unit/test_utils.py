from http import HTTPStatus

import pytest

from dio_bank.utils import is_blank, missing_fields, requires_role


def test_requires_role_success(mocker):
    # given
    mock_user = mocker.Mock()
    mock_user.role.name = "admin"
    mocker.patch("dio_bank.utils.get_jwt_identity", return_value="1")
    mocker.patch("dio_bank.utils.db.get_or_404", return_value=mock_user)
    decorated_function = requires_role("admin")(lambda: "success")

    # when
    result = decorated_function()

    # then
    assert result == "success"


def test_requires_role_fail(mocker):
    # given
    mock_user = mocker.Mock()
    mock_user.role.name = "normal"
    mocker.patch("dio_bank.utils.get_jwt_identity", return_value="1")
    mocker.patch("dio_bank.utils.db.get_or_404", return_value=mock_user)
    decorated_function = requires_role("admin")(lambda: "success")

    # when
    result = decorated_function()

    # then
    assert result == (
        {"message": "Você não tem permissão para acessar este recurso."},
        HTTPStatus.FORBIDDEN,
    )


@pytest.mark.parametrize(
    "value,expected",
    [(None, True), ("", True), ("   ", True), ("abc", False), (0, False), (1, False)],
)
def test_is_blank(value, expected):
    assert is_blank(value) is expected


def test_missing_fields():
    data = {"username": "john", "email": " ", "role_id": 1}

    assert missing_fields(data, ["username", "email", "password", "role_id"]) == ["email", "password"]
