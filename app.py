from flask import Flask, request, render_template
import sqlite3

app = Flask(__name__)

DATABASE = "reflex.db"


def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def create_database():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS deliveries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_phone TEXT NOT NULL,
            address TEXT NOT NULL,
            item TEXT NOT NULL,
            status TEXT NOT NULL,
            rider_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def add_users():
    connection = get_db_connection()

    users = [
        ("Happy", "RETAILER"),
        ("Peter", "DISPATCHER"),
        ("David", "RIDER")
    ]

    for user in users:
        existing_user = connection.execute(
            "SELECT * FROM users WHERE name = ?",
            (user[0],)
        ).fetchone()

        if existing_user is None:
            connection.execute(
                "INSERT INTO users (name, role) VALUES (?, ?)",
                user
            )

    connection.commit()
    connection.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/deliveries", methods=["POST"])
def create_delivery():
    data = request.get_json()

    if not data:
        return {
            "message": "No delivery data provided"
        }, 400

    customer_name = data.get("customer_name")
    customer_phone = data.get("customer_phone")
    address = data.get("address")
    item = data.get("item")

    if not customer_name:
        return {
            "message": "Customer name is required"
        }, 400

    if not customer_phone:
        return {
            "message": "Customer phone is required"
        }, 400

    if not address:
        return {
            "message": "Delivery address is required"
        }, 400

    if not item:
        return {
            "message": "Item is required"
        }, 400

    connection = get_db_connection()

    cursor = connection.execute("""
        INSERT INTO deliveries
        (customer_name, customer_phone, address, item, status)
        VALUES (?, ?, ?, ?, ?)
    """, (
        customer_name,
        customer_phone,
        address,
        item,
        "OPEN"
    ))

    connection.commit()

    delivery_id = cursor.lastrowid

    connection.close()

    return {
        "message": "Delivery created successfully",
        "delivery_id": delivery_id,
        "status": "OPEN"
    }, 201


@app.route("/deliveries", methods=["GET"])
def get_deliveries():
    connection = get_db_connection()

    deliveries = connection.execute(
        "SELECT * FROM deliveries"
    ).fetchall()

    connection.close()

    return {
        "deliveries": [dict(delivery) for delivery in deliveries]
    }


@app.route("/deliveries/<int:delivery_id>/assign", methods=["PUT"])
def assign_rider(delivery_id):
    data = request.get_json()

    rider_id = data["rider_id"]

    connection = get_db_connection()

    rider = connection.execute(
        "SELECT * FROM users WHERE id = ? AND role = 'RIDER'",
        (rider_id,)
    ).fetchone()

    if rider is None:
        connection.close()

        return {
            "message": "Rider not found"
        }, 404

    delivery = connection.execute(
        "SELECT * FROM deliveries WHERE id = ?",
        (delivery_id,)
    ).fetchone()

    if delivery is None:
        connection.close()

        return {
            "message": "Delivery not found"
        }, 404

    if delivery["status"] != "OPEN":
        connection.close()

        return {
            "message": "Delivery is not open for assignment"
        }, 400

    connection.execute("""
        UPDATE deliveries
        SET rider_id = ?, status = 'ASSIGNED'
        WHERE id = ?
    """, (rider_id, delivery_id))

    connection.commit()
    connection.close()

    return {
        "message": "Rider assigned successfully",
        "delivery_id": delivery_id,
        "rider_id": rider_id,
        "status": "ASSIGNED"
    }


@app.route("/deliveries/<int:delivery_id>/status", methods=["PUT"])
def update_status(delivery_id):
    data = request.get_json()

    new_status = data["status"]

    allowed_statuses = ["PICKED UP", "DELIVERED"]

    if new_status not in allowed_statuses:
        return {
            "message": "Invalid status"
        }, 400

    connection = get_db_connection()

    delivery = connection.execute(
        "SELECT * FROM deliveries WHERE id = ?",
        (delivery_id,)
    ).fetchone()

    if delivery is None:
        connection.close()

        return {
            "message": "Delivery not found"
        }, 404

    current_status = delivery["status"]

    if current_status == "ASSIGNED" and new_status != "PICKED UP":
        connection.close()

        return {
            "message": "Delivery must be picked up first"
        }, 400

    if current_status == "PICKED UP" and new_status != "DELIVERED":
        connection.close()

        return {
            "message": "Delivery must be delivered next"
        }, 400

    if current_status == "DELIVERED":
        connection.close()

        return {
            "message": "Delivery is already completed"
        }, 400

    connection.execute(
        "UPDATE deliveries SET status = ? WHERE id = ?",
        (new_status, delivery_id)
    )

    connection.commit()
    connection.close()

    return {
        "message": "Delivery status updated successfully",
        "delivery_id": delivery_id,
        "status": new_status
    }



if __name__ == "__main__":
    create_database()
    add_users()
    app.run(debug=True)