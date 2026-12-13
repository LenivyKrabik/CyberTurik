from httpx import AsyncClient

async def test_ping(client: AsyncClient):
    response = await client.get("/ping")

    assert response.status_code == 200

async def test_db_connection(client: AsyncClient):
    response = await client.get("/testdb")

    assert response.status_code == 200
    assert {
        "first_name":"Aleksi",
        "last_name":"Virolainen",
        "player_id":3,
        "date_of_birth":"1997-03-30",
        "nickname":"Aleksib",
        "country":"Other"
        } in response.json()