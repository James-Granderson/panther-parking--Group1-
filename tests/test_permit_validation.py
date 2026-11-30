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



def test_driver_only_sees_own_permits(client, register_and_login):
    register_and_login("first@pvamu.edu")
    client.post("/vehicles/", data=CAR)
    client.post("/permits/", data={
        "vehicle_id": "1",
        "zone": "Student"
    })

    response = client.get("/permits/")
    assert b"ABC123" in response.data
    assert b"pending" in response.data

    client.get("/auth/logout")
    register_and_login("second@pvamu.edu")

    response = client.get("/permits/")

    assert response.status_code == 200
    assert b"ABC123" not in response.data
    assert b"No permit applications yet." in response.data


def test_driver_sees_updated_permit_status(client, app, register_and_login):
    register_and_login()
    client.post("/vehicles/", data=CAR)
    client.post("/permits/", data={
        "vehicle_id": "1",
        "zone": "Student"
    })

    for status in ("approved", "rejected"):
        with app.app_context():
            db = get_db()
            db.execute(
                "UPDATE permit SET status = ? WHERE id = 1",
                (status,)
            )
            db.commit()

        response = client.get("/permits/")
        assert response.status_code == 200
        assert status.encode() in response.data
