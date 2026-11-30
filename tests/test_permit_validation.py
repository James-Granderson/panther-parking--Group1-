from app.db import get_db

CAR = {
    "plate": "ABC123",
    "make": "Toyota",
    "model": "Corolla",
    "color": "Blue"
}


def test_missing_vehicle(client, app, register_and_login):
    register_and_login()
    client.post("/vehicles/", data=CAR)

    response = client.post(
        "/permits/",
        data={"zone": "Student"},
        follow_redirects=True
    )

    assert b"Choose one of your vehicles." in response.data

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM permit"
        ).fetchone()[0]
        assert count == 0


def test_invalid_vehicle_id(client, app, register_and_login):
    register_and_login()
    client.post("/vehicles/", data=CAR)

    response = client.post(
        "/permits/",
        data={"vehicle_id": "abc", "zone": "Student"},
        follow_redirects=True
    )

    assert b"Choose one of your vehicles." in response.data

    with app.app_context():
        count = get_db().execute(
            "SELECT COUNT(*) FROM permit"
        ).fetchone()[0]
        assert count == 0
