"""
TripMate - Travel & Food Planner
Flask application implementing the TripMate product backlog (US1-US13).
"""
import os
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", f"sqlite:///{os.path.join(basedir, 'tripmate.db')}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")

db = SQLAlchemy(app)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
class Trip(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    destination = db.Column(db.String(120), nullable=False)
    start_date = db.Column(db.String(20), nullable=False)
    end_date = db.Column(db.String(20), nullable=False)
    budget = db.Column(db.Float, default=0.0)
    food_budget = db.Column(db.Float, default=0.0)

    itinerary_items = db.relationship(
        "ItineraryItem", backref="trip", cascade="all, delete-orphan"
    )
    restaurants = db.relationship(
        "Restaurant", backref="trip", cascade="all, delete-orphan"
    )
    expenses = db.relationship(
        "FoodExpense", backref="trip", cascade="all, delete-orphan"
    )
    packing_items = db.relationship(
        "PackingItem", backref="trip", cascade="all, delete-orphan"
    )

    @property
    def total_food_spent(self):
        return sum(e.cost for e in self.expenses)

    @property
    def food_budget_remaining(self):
        return self.food_budget - self.total_food_spent


class ItineraryItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trip.id"), nullable=False)
    day_date = db.Column(db.String(20), nullable=False)
    time = db.Column(db.String(20))
    activity = db.Column(db.String(200), nullable=False)
    notes = db.Column(db.String(300))


class Restaurant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trip.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    cuisine = db.Column(db.String(60), nullable=False)
    visited = db.Column(db.Boolean, default=False)
    rating = db.Column(db.Integer)  # 1-5, null until rated

    expenses = db.relationship(
        "FoodExpense", backref="restaurant", cascade="all, delete-orphan"
    )


class FoodExpense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trip.id"), nullable=False)
    restaurant_id = db.Column(db.Integer, db.ForeignKey("restaurant.id"))
    description = db.Column(db.String(200), nullable=False)
    cost = db.Column(db.Float, nullable=False)
    date = db.Column(db.String(20))


class PackingItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey("trip.id"), nullable=False)
    item = db.Column(db.String(120), nullable=False)
    packed = db.Column(db.Boolean, default=False)


# ---------------------------------------------------------------------------
# Dashboard - US13
# ---------------------------------------------------------------------------
@app.route("/")
def dashboard():
    trips = Trip.query.all()
    return render_template("dashboard.html", trips=trips)


# ---------------------------------------------------------------------------
# Trips - US1 create, US2 edit, US3 delete, US4 view all
# ---------------------------------------------------------------------------
@app.route("/trips")
def trip_list():
    trips = Trip.query.all()
    return render_template("trips.html", trips=trips)


@app.route("/trips/new", methods=["GET", "POST"])
def trip_new():
    if request.method == "POST":
        trip = Trip(
            name=request.form["name"],
            destination=request.form["destination"],
            start_date=request.form["start_date"],
            end_date=request.form["end_date"],
            budget=float(request.form.get("budget") or 0),
            food_budget=float(request.form.get("food_budget") or 0),
        )
        db.session.add(trip)
        db.session.commit()
        flash("Trip created.", "success")
        return redirect(url_for("trip_detail", trip_id=trip.id))
    return render_template("trip_form.html", trip=None)


@app.route("/trips/<int:trip_id>")
def trip_detail(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    return render_template("trip_detail.html", trip=trip)


@app.route("/trips/<int:trip_id>/edit", methods=["GET", "POST"])
def trip_edit(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if request.method == "POST":
        trip.name = request.form["name"]
        trip.destination = request.form["destination"]
        trip.start_date = request.form["start_date"]
        trip.end_date = request.form["end_date"]
        trip.budget = float(request.form.get("budget") or 0)
        trip.food_budget = float(request.form.get("food_budget") or 0)
        db.session.commit()
        flash("Trip updated.", "success")
        return redirect(url_for("trip_detail", trip_id=trip.id))
    return render_template("trip_form.html", trip=trip)


@app.route("/trips/<int:trip_id>/delete", methods=["POST"])
def trip_delete(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    db.session.delete(trip)
    db.session.commit()
    flash("Trip deleted.", "info")
    return redirect(url_for("trip_list"))


# ---------------------------------------------------------------------------
# Itinerary - US5
# ---------------------------------------------------------------------------
@app.route("/trips/<int:trip_id>/itinerary", methods=["GET", "POST"])
def itinerary(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if request.method == "POST":
        item = ItineraryItem(
            trip_id=trip.id,
            day_date=request.form["day_date"],
            time=request.form.get("time", ""),
            activity=request.form["activity"],
            notes=request.form.get("notes", ""),
        )
        db.session.add(item)
        db.session.commit()
        flash("Itinerary item added.", "success")
        return redirect(url_for("itinerary", trip_id=trip.id))
    items = sorted(trip.itinerary_items, key=lambda i: (i.day_date, i.time or ""))
    return render_template("itinerary.html", trip=trip, items=items)


@app.route("/itinerary/<int:item_id>/delete", methods=["POST"])
def itinerary_delete(item_id):
    item = ItineraryItem.query.get_or_404(item_id)
    trip_id = item.trip_id
    db.session.delete(item)
    db.session.commit()
    return redirect(url_for("itinerary", trip_id=trip_id))


# ---------------------------------------------------------------------------
# Budget - US6
# ---------------------------------------------------------------------------
@app.route("/trips/<int:trip_id>/budget")
def budget(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    return render_template("budget.html", trip=trip)


# ---------------------------------------------------------------------------
# Packing checklist - US7
# ---------------------------------------------------------------------------
@app.route("/trips/<int:trip_id>/packing", methods=["GET", "POST"])
def packing(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if request.method == "POST":
        item = PackingItem(trip_id=trip.id, item=request.form["item"])
        db.session.add(item)
        db.session.commit()
        return redirect(url_for("packing", trip_id=trip.id))
    return render_template("packing.html", trip=trip)


@app.route("/packing/<int:item_id>/toggle", methods=["POST"])
def packing_toggle(item_id):
    item = PackingItem.query.get_or_404(item_id)
    item.packed = not item.packed
    db.session.commit()
    return redirect(url_for("packing", trip_id=item.trip_id))


@app.route("/packing/<int:item_id>/delete", methods=["POST"])
def packing_delete(item_id):
    item = PackingItem.query.get_or_404(item_id)
    trip_id = item.trip_id
    db.session.delete(item)
    db.session.commit()
    return redirect(url_for("packing", trip_id=trip_id))


# ---------------------------------------------------------------------------
# Restaurants - US8 add, US10 rate, US11 filter by cuisine
# ---------------------------------------------------------------------------
@app.route("/trips/<int:trip_id>/restaurants", methods=["GET", "POST"])
def restaurants(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if request.method == "POST":
        r = Restaurant(
            trip_id=trip.id,
            name=request.form["name"],
            cuisine=request.form["cuisine"],
        )
        db.session.add(r)
        db.session.commit()
        flash("Restaurant added.", "success")
        return redirect(url_for("restaurants", trip_id=trip.id))

    cuisine_filter = request.args.get("cuisine", "")
    query = Restaurant.query.filter_by(trip_id=trip.id)
    if cuisine_filter:
        query = query.filter_by(cuisine=cuisine_filter)
    restaurant_list = query.all()

    cuisines = sorted({r.cuisine for r in trip.restaurants})
    return render_template(
        "restaurants.html",
        trip=trip,
        restaurants=restaurant_list,
        cuisines=cuisines,
        selected_cuisine=cuisine_filter,
    )


@app.route("/restaurants/<int:restaurant_id>/rate", methods=["POST"])
def restaurant_rate(restaurant_id):
    r = Restaurant.query.get_or_404(restaurant_id)
    r.rating = int(request.form["rating"])
    r.visited = True
    db.session.commit()
    return redirect(url_for("restaurants", trip_id=r.trip_id))


@app.route("/restaurants/<int:restaurant_id>/delete", methods=["POST"])
def restaurant_delete(restaurant_id):
    r = Restaurant.query.get_or_404(restaurant_id)
    trip_id = r.trip_id
    db.session.delete(r)
    db.session.commit()
    return redirect(url_for("restaurants", trip_id=trip_id))


# ---------------------------------------------------------------------------
# Food expenses - US9 record, US12 compare to food budget
# ---------------------------------------------------------------------------
@app.route("/trips/<int:trip_id>/expenses", methods=["GET", "POST"])
def expenses(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if request.method == "POST":
        expense = FoodExpense(
            trip_id=trip.id,
            restaurant_id=request.form.get("restaurant_id") or None,
            description=request.form["description"],
            cost=float(request.form["cost"]),
            date=request.form.get("date", ""),
        )
        db.session.add(expense)
        db.session.commit()
        flash("Expense recorded.", "success")
        return redirect(url_for("expenses", trip_id=trip.id))
    return render_template("expenses.html", trip=trip)


@app.route("/expenses/<int:expense_id>/delete", methods=["POST"])
def expense_delete(expense_id):
    expense = FoodExpense.query.get_or_404(expense_id)
    trip_id = expense.trip_id
    db.session.delete(expense)
    db.session.commit()
    return redirect(url_for("expenses", trip_id=trip_id))


# ---------------------------------------------------------------------------
# Health check (useful for Docker / AWS smoke tests)
# ---------------------------------------------------------------------------
@app.route("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}


def create_tables():
    with app.app_context():
        db.create_all()


if __name__ == "__main__":
    create_tables()
    app.run(host="0.0.0.0", port=5000, debug=True)
else:
    create_tables()
