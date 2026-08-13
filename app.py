import os
from flask import Flask, render_template, request, redirect, url_for, flash
import supabase_client

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-change-me")

MENU = {
    "pizza": {"name": "Pizza", "price": 9.99, "emoji": "🍕"},
    "burger": {"name": "Burger", "price": 7.49, "emoji": "🍔"},
    "pasta": {"name": "Pasta", "price": 8.99, "emoji": "🍝"},
    "salad": {"name": "Salad", "price": 6.49, "emoji": "🥗"},
    "sandwich": {"name": "Sandwich", "price": 5.99, "emoji": "🥪"},
    "soup": {"name": "Soup", "price": 4.99, "emoji": "🍲"},
    "dessert": {"name": "Dessert", "price": 5.49, "emoji": "🍰"},
    "drink": {"name": "Drink", "price": 2.49, "emoji": "🥤"},
}


@app.route("/")
def index():
    ready = supabase_client.table_ready()
    return render_template("index.html", menu=MENU, ready=ready)


@app.route("/orders")
def orders_page():
    orders = supabase_client.get_orders()
    return render_template("orders.html", orders=orders, menu=MENU)


@app.route("/order", methods=["POST"])
def order():
    customer = request.form.get("customer", "").strip()
    food = request.form.get("food", "").strip()
    quantity = request.form.get("quantity", "1")
    message = request.form.get("message", "").strip()

    if not customer:
        flash("Please enter the customer name before placing the order.", "error")
        return redirect(url_for("index"))

    item = MENU.get(food)
    if item is None:
        flash("Please select a food item before placing the order.", "error")
        return redirect(url_for("index"))

    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, quantity)

    total = round(item["price"] * quantity, 2)

    order_data = {
        "customer": customer,
        "food": food,
        "food_name": item["name"],
        "emoji": item["emoji"],
        "price": item["price"],
        "quantity": quantity,
        "total": total,
        "message": message,
    }

    try:
        created = supabase_client.create_order(order_data)
    except supabase_client.SupabaseError as exc:
        detail = f" — {exc.details}" if exc.details else ""
        flash(f"Order was NOT saved. Supabase error: {exc}{detail}", "error")
        return redirect(url_for("index"))

    if not created:
        flash("Order was NOT saved. Supabase returned no rows. Please try again.", "error")
        return redirect(url_for("index"))

    flash(f"Order saved successfully for {customer}!", "success")
    return redirect(url_for("orders_page"))


if __name__ == "__main__":
    app.run(debug=True)