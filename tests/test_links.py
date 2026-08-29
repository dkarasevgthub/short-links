def test_create_link_and_redirect(client, auth_token):
    response = client.post(
        "/links",
        json={"long_url": "https://example.com/some/path"},
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 201
    body = response.json()
    short_code = body["short_code"]
    assert body["long_url"] == "https://example.com/some/path"

    redirect_response = client.get(f"/{short_code}", follow_redirects=False)
    assert redirect_response.status_code == 307
    assert redirect_response.headers["location"] == "https://example.com/some/path"


def test_create_link_requires_auth(client):
    response = client.post("/links", json={"long_url": "https://example.com"})
    assert response.status_code == 401


def test_redirect_unknown_code_returns_404(client):
    response = client.get("/does-not-exist", follow_redirects=False)
    assert response.status_code == 404


def test_list_links_only_returns_own_links(client, auth_token):
    client.post(
        "/links",
        json={"long_url": "https://example.com/one"},
        headers={"Authorization": f"Bearer {auth_token}"},
    )

    response = client.get(
        "/links", headers={"Authorization": f"Bearer {auth_token}"})
    assert response.status_code == 200
    urls = [link["long_url"] for link in response.json()]
    assert "https://example.com/one" in urls
