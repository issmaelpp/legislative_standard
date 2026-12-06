def test_root_and_legacy_web_pages_are_not_found(client):
    for path in ("/", "/auth/login", "/auth/register", "/people", "/people/person-1"):
        response = client.get(path)
        assert response.status_code == 404


def test_api_documentation_remains_available(client):
    for path in ("/docs", "/redoc", "/openapi.json"):
        response = client.get(path)
        assert response.status_code == 200


def test_favicon_serves_existing_svg(client):
    response = client.get("/favicon.ico")

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml"
    assert response.content.lstrip().startswith(b"<svg")
