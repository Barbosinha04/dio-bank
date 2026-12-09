from http import HTTPStatus


def test_index_serves_frontend(client):
    response = client.get("/")

    assert response.status_code == HTTPStatus.OK
    assert b"DIO Bank" in response.data
    response.close()


def test_unknown_route_returns_json_404(client):
    response = client.get("/nao-existe")

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json == {"message": "Recurso não encontrado."}
