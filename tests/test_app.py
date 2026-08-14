import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module  # noqa: E402


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp()
    app_module.app.config["TESTING"] = True
    app_module.app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    with app_module.app.app_context():
        app_module.db.drop_all()
        app_module.db.create_all()
    with app_module.app.test_client() as client:
        yield client
    os.close(db_fd)
    os.unlink(db_path)


def create_trip(client, name="Japan Trip"):
    return client.post(
        "/trips/new",
        data={
            "name": name,
            "destination": "Tokyo",
            "start_date": "2026-09-01",
            "end_date": "2026-09-10",
            "budget": "2000",
            "food_budget": "500",
        },
        follow_redirects=True,
    )


def test_dashboard_loads(client):
    resp = client.get("/")
    assert resp.status_code == 200


def test_create_trip(client):
    resp = create_trip(client)
    assert resp.status_code == 200
    assert b"Japan Trip" in resp.data


def test_view_all_trips(client):
    create_trip(client)
    resp = client.get("/trips")
    assert b"Japan Trip" in resp.data


def test_edit_trip(client):
    create_trip(client)
    trip = app_module.Trip.query.first()
    resp = client.post(
        f"/trips/{trip.id}/edit",
        data={
            "name": "Japan Trip Updated",
            "destination": "Osaka",
            "start_date": "2026-09-01",
            "end_date": "2026-09-10",
            "budget": "2500",
            "food_budget": "600",
        },
        follow_redirects=True,
    )
    assert b"Japan Trip Updated" in resp.data


def test_delete_trip(client):
    create_trip(client)
    trip = app_module.Trip.query.first()
    resp = client.post(f"/trips/{trip.id}/delete", follow_redirects=True)
    assert resp.status_code == 200
    assert app_module.Trip.query.count() == 0


def test_add_itinerary_item(client):
    create_trip(client)
    trip = app_module.Trip.query.first()
    resp = client.post(
        f"/trips/{trip.id}/itinerary",
        data={
            "day_date": "2026-09-02",
            "time": "09:00",
            "activity": "Visit Senso-ji",
            "notes": "Bring camera",
        },
        follow_redirects=True,
    )
    assert b"Senso-ji" in resp.data


def test_packing_checklist(client):
    create_trip(client)
    trip = app_module.Trip.query.first()
    client.post(f"/trips/{trip.id}/packing", data={"item": "Passport"}, follow_redirects=True)
    item = app_module.PackingItem.query.first()
    assert item.packed is False
    client.post(f"/packing/{item.id}/toggle", follow_redirects=True)
    item = app_module.PackingItem.query.get(item.id)
    assert item.packed is True


def test_add_restaurant_and_filter_by_cuisine(client):
    create_trip(client)
    trip = app_module.Trip.query.first()
    client.post(
        f"/trips/{trip.id}/restaurants",
        data={"name": "Ichiran Ramen", "cuisine": "Japanese"},
        follow_redirects=True,
    )
    resp = client.get(f"/trips/{trip.id}/restaurants?cuisine=Japanese")
    assert b"Ichiran Ramen" in resp.data
    resp_empty = client.get(f"/trips/{trip.id}/restaurants?cuisine=Italian")
    assert b"Ichiran Ramen" not in resp_empty.data


def test_rate_restaurant(client):
    create_trip(client)
    trip = app_module.Trip.query.first()
    client.post(
        f"/trips/{trip.id}/restaurants",
        data={"name": "Ichiran Ramen", "cuisine": "Japanese"},
        follow_redirects=True,
    )
    restaurant = app_module.Restaurant.query.first()
    client.post(f"/restaurants/{restaurant.id}/rate", data={"rating": "5"}, follow_redirects=True)
    restaurant = app_module.Restaurant.query.get(restaurant.id)
    assert restaurant.rating == 5
    assert restaurant.visited is True


def test_record_food_expense_and_totals(client):
    create_trip(client)
    trip = app_module.Trip.query.first()
    client.post(
        f"/trips/{trip.id}/expenses",
        data={"description": "Ramen dinner", "cost": "25.50", "date": "2026-09-02"},
        follow_redirects=True,
    )
    trip = app_module.Trip.query.get(trip.id)
    assert trip.total_food_spent == 25.50
    assert trip.food_budget_remaining == 500 - 25.50


def test_budget_page(client):
    create_trip(client)
    trip = app_module.Trip.query.first()
    resp = client.get(f"/trips/{trip.id}/budget")
    assert resp.status_code == 200


def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"
