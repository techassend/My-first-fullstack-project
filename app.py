
from flask import Flask, render_template, jsonify, request
import sqlite3
import uuid
import os
from datetime import datetime, timezone

app = Flask(
    __name__,
    template_folder="frontend/templates",
    static_folder="frontend/static"
)

# ======================================
# DATABASE CONFIGURATION
# ======================================

DATABASE = os.path.join(app.root_path, "techvault.db")


def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ======================================
# DEFAULT PRODUCTS
# ======================================

DEFAULT_PRODUCTS = [
    {
        "id": 1,
        "name": "iPhone 15 Pro",
        "category": "Phones",
        "price": 1200000,
        "image": "https://iwant.com.co/cdn/shop/files/iPhone15ProNatural-2_11903f2b-14f9-4780-b2c7-bb40c349686b.png?v=1696107431&width=1946",
        "stock": 10
    },
    {
        "id": 2,
        "name": "MacBook Pro",
        "category": "Laptops",
        "price": 2500000,
        "image": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=600",
        "stock": 10
    },
    {
        "id": 3,
        "name": "AirPods Pro",
        "category": "Accessories",
        "price": 350000,
        "image": "https://images.unsplash.com/photo-1606841837239-c5a1a4a07af7?w=600",
        "stock": 10
    },
    {
        "id": 4,
        "name": "Smart Watch",
        "category": "Accessories",
        "price": 180000,
        "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600",
        "stock": 10
    }
]


# ======================================
# CREATE DATABASE TABLES
# ======================================

def init_db():

    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            customer_phone TEXT NOT NULL,
            customer_address TEXT NOT NULL,
            customer_city TEXT NOT NULL,
            total REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id)
                ON DELETE CASCADE
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            image TEXT NOT NULL DEFAULT '',
            stock INTEGER NOT NULL DEFAULT 0
        )
    """)

    # STORE SETTINGS TABLE
    connection.execute("""
        CREATE TABLE IF NOT EXISTS store_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            store_name TEXT NOT NULL DEFAULT 'TECHVAULT',
            store_email TEXT DEFAULT '',
            store_phone TEXT DEFAULT '',
            store_address TEXT DEFAULT '',
            currency TEXT NOT NULL DEFAULT 'NGN',
            store_description TEXT DEFAULT ''
        )
    """)

    # CREATE DEFAULT SETTINGS ONLY IF THEY DO NOT EXIST
    connection.execute("""
        INSERT OR IGNORE INTO store_settings (id)
        VALUES (1)
    """)

    product_count = connection.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    if product_count == 0:

        connection.executemany("""
            INSERT INTO products
            (id, name, category, price, image, stock)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (
                p["id"],
                p["name"],
                p["category"],
                p["price"],
                p["image"],
                p["stock"]
            )
            for p in DEFAULT_PRODUCTS
        ])

    connection.commit()
    connection.close()


# INITIALIZE DATABASE TABLES
init_db()


# ======================================
# STORE SETTINGS API
# ======================================

@app.route("/api/admin/settings", methods=["GET"])
def get_store_settings():

    connection = get_db_connection()

    settings = connection.execute("""
        SELECT * FROM store_settings WHERE id = 1
    """).fetchone()

    connection.close()

    return jsonify(dict(settings))


@app.route("/api/admin/settings", methods=["PUT"])
def update_store_settings():

    data = request.get_json()

    required_fields = [
        "store_name",
        "store_email",
        "store_phone",
        "store_address",
        "currency",
        "store_description"
    ]

    if not data or any(
        field not in data for field in required_fields
    ):
        return jsonify({"error": "Missing settings fields"}), 400

    connection = get_db_connection()

    connection.execute("""
        UPDATE store_settings
        SET store_name = ?,
            store_email = ?,
            store_phone = ?,
            store_address = ?,
            currency = ?,
            store_description = ?
        WHERE id = 1
    """, tuple(data[field] for field in required_fields))

    connection.commit()
    connection.close()

    return jsonify({
        "message": "Store settings saved successfully"
    })

# ======================================
# HOMEPAGE
# ======================================

@app.route("/")
def home():

    connection = get_db_connection()

    settings = connection.execute("""
        SELECT * FROM store_settings
        WHERE id = 1
    """).fetchone()

    connection.close()

    return render_template(
        "index.html",
        store_settings=dict(settings)
    )

# ======================================
# SHOPPING CART PAGE
# ======================================

@app.route("/cart")
def cart():
    return render_template("cart.html")


# ======================================
# CHECKOUT PAGE
# ======================================

@app.route("/checkout")
def checkout():
    return render_template("checkout.html")


# ======================================
# ORDER CONFIRMATION PAGE
# ======================================

@app.route("/confirmation")
def confirmation():
    return render_template("confirmation.html")


# ======================================
# ADMIN DASHBOARD
# ======================================

@app.route("/admin")
def admin():
    return render_template("admin.html")


# ======================================
# ADMIN PRODUCT MANAGEMENT PAGE
# ======================================

@app.route("/admin/products")
def admin_products():
    return render_template("admin_products.html")

# ======================================
# ADMIN INVENTORY MANAGEMENT PAGE
# ======================================

@app.route("/admin/inventory")
def admin_inventory():
    return render_template("admin_inventory.html")

# ======================================
# ADMIN SALES ANALYTICS PAGE
# ======================================

@app.route("/admin/analytics")
def admin_analytics():
    return render_template("admin_analytics.html")

# ======================================
# ADMIN REPORTS PAGE
# ======================================

@app.route("/admin/reports")
def admin_reports():
    return render_template("admin_reports.html")


@app.route("/admin/settings")
def admin_settings():
    return render_template("admin_settings.html")

# ======================================
# ADMIN ORDER MANAGEMENT PAGE
# ======================================

@app.route("/admin/orders")
def admin_orders():
    return render_template("admin_orders.html")


# ======================================
# ADMIN CUSTOMER MANAGEMENT PAGE
# ======================================

@app.route("/admin/customers")
def admin_customers():
    return render_template("admin_customers.html")


# ======================================
# GET ALL CUSTOMERS
# ======================================

@app.route("/api/admin/customers", methods=["GET"])
def get_all_customers():

    connection = get_db_connection()

    customers = connection.execute("""
        SELECT
            customer_email,

            (
                SELECT customer_name
                FROM orders AS latest
                WHERE latest.customer_email = orders.customer_email
                ORDER BY created_at DESC, id DESC
                LIMIT 1
            ) AS customer_name,

            (
                SELECT customer_phone
                FROM orders AS latest
                WHERE latest.customer_email = orders.customer_email
                ORDER BY created_at DESC, id DESC
                LIMIT 1
            ) AS customer_phone,

            (
                SELECT customer_city
                FROM orders AS latest
                WHERE latest.customer_email = orders.customer_email
                ORDER BY created_at DESC, id DESC
                LIMIT 1
            ) AS customer_city,

            COUNT(*) AS total_orders,
            SUM(total) AS total_spent,
            MAX(created_at) AS last_order

        FROM orders

        GROUP BY customer_email

        ORDER BY last_order DESC

    """).fetchall()

    connection.close()

    return jsonify({
        "total_customers": len(customers),
        "customers": [dict(customer) for customer in customers]
    })


# ======================================
# PRODUCT API - GET ALL PRODUCTS
# ======================================

@app.route("/api/products", methods=["GET"])
def get_products():

    connection = get_db_connection()

    products = connection.execute("""
        SELECT id, name, category, price, image, stock
        FROM products
        ORDER BY id
    """).fetchall()

    connection.close()

    return jsonify([dict(product) for product in products])


# ======================================
# PRODUCT API - ADD PRODUCT
# ======================================

@app.route("/api/products", methods=["POST"])
def add_product():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid product data"}), 400

    name = data.get("name")
    category = data.get("category")
    image = data.get("image", "")
    price = data.get("price")
    stock = data.get("stock")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Product name is required"}), 400

    if not isinstance(category, str) or not category.strip():
        return jsonify({"error": "Product category is required"}), 400

    if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
        return jsonify({"error": "Enter a valid price"}), 400

    if type(stock) is not int or stock < 0:
        return jsonify({"error": "Enter a valid stock quantity"}), 400

    if not isinstance(image, str):
        return jsonify({"error": "Image URL must be text"}), 400

    connection = get_db_connection()

    cursor = connection.execute("""
        INSERT INTO products
        (name, category, price, image, stock)
        VALUES (?, ?, ?, ?, ?)
    """, (
        name.strip(),
        category.strip(),
        price,
        image.strip(),
        stock
    ))

    connection.commit()

    product_id = cursor.lastrowid

    product = connection.execute("""
        SELECT * FROM products WHERE id = ?
    """, (product_id,)).fetchone()

    connection.close()

    return jsonify(dict(product)), 201


# ======================================
# PRODUCT API - UPDATE PRODUCT
# ======================================

@app.route("/api/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid product data"}), 400

    name = data.get("name")
    category = data.get("category")
    image = data.get("image", "")
    price = data.get("price")
    stock = data.get("stock")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Product name is required"}), 400

    if not isinstance(category, str) or not category.strip():
        return jsonify({"error": "Product category is required"}), 400

    if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
        return jsonify({"error": "Enter a valid price"}), 400

    if type(stock) is not int or stock < 0:
        return jsonify({"error": "Enter a valid stock quantity"}), 400

    if not isinstance(image, str):
        return jsonify({"error": "Image URL must be text"}), 400

    connection = get_db_connection()

    cursor = connection.execute("""
        UPDATE products
        SET name = ?,
            category = ?,
            price = ?,
            image = ?,
            stock = ?
        WHERE id = ?
    """, (
        name.strip(),
        category.strip(),
        price,
        image.strip(),
        stock,
        product_id
    ))

    connection.commit()

    if cursor.rowcount == 0:
        connection.close()
        return jsonify({"error": "Product not found"}), 404

    product = connection.execute("""
        SELECT * FROM products WHERE id = ?
    """, (product_id,)).fetchone()

    connection.close()

    return jsonify(dict(product))


# ======================================
# PRODUCT API - DELETE PRODUCT
# ======================================

@app.route("/api/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):

    connection = get_db_connection()

    cursor = connection.execute("""
        DELETE FROM products WHERE id = ?
    """, (product_id,))

    connection.commit()
    connection.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Product not found"}), 404

    return jsonify({
        "message": "Product deleted successfully"
    })


# ======================================
# CREATE CUSTOMER ORDER
# ======================================

@app.route("/api/orders", methods=["POST"])
def create_order():

    data = request.get_json(silent=True) or {}

    customer_name = data.get("customer_name")
    customer_email = data.get("customer_email")
    customer_phone = data.get("customer_phone")
    customer_address = data.get("customer_address")
    customer_city = data.get("customer_city")
    cart_items = data.get("items", [])

    if not all([
        customer_name,
        customer_email,
        customer_phone,
        customer_address,
        customer_city
    ]):
        return jsonify({
            "error": "Please provide all customer details."
        }), 400

    if not isinstance(cart_items, list) or not cart_items:
        return jsonify({"error": "Your cart is empty."}), 400

    quantities = {}

    try:
        for item in cart_items:

            product_id = int(item.get("id"))
            quantity = int(item.get("quantity"))

            if product_id <= 0 or quantity <= 0:
                return jsonify({
                    "error": "Invalid product or quantity."
                }), 400

            quantities[product_id] = (
                quantities.get(product_id, 0) + quantity
            )

    except (TypeError, ValueError, AttributeError):
        return jsonify({
            "error": "Invalid cart information."
        }), 400

    conn = get_db_connection()

    try:

        conn.execute("BEGIN IMMEDIATE")

        order_id = str(uuid.uuid4())
        order_items = []
        total = 0

        for product_id, quantity in quantities.items():

            product = conn.execute("""
                SELECT id, name, price, stock
                FROM products
                WHERE id = ?
            """, (product_id,)).fetchone()

            if product is None:
                conn.rollback()
                return jsonify({
                    "error": f"Product with ID {product_id} was not found."
                }), 404

            if quantity > product["stock"]:
                conn.rollback()
                return jsonify({
                    "error": (
                        f"Only {product['stock']} units of "
                        f"{product['name']} are available."
                    )
                }), 409

            subtotal = product["price"] * quantity
            total += subtotal

            order_items.append({
                "id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity,
                "subtotal": subtotal
            })

        conn.execute("""
            INSERT INTO orders (
                order_id,
                customer_name,
                customer_email,
                customer_phone,
                customer_address,
                customer_city,
                total,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            order_id,
            customer_name,
            customer_email,
            customer_phone,
            customer_address,
            customer_city,
            total,
            "Pending",
            datetime.now(timezone.utc).isoformat()
        ))

        for item in order_items:

            conn.execute("""
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    product_name,
                    price,
                    quantity,
                    subtotal
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                order_id,
                item["id"],
                item["name"],
                item["price"],
                item["quantity"],
                item["subtotal"]
            ))

            conn.execute("""
                UPDATE products
                SET stock = stock - ?
                WHERE id = ? AND stock >= ?
            """, (
                item["quantity"],
                item["id"],
                item["quantity"]
            ))

            if conn.execute("SELECT changes()").fetchone()[0] != 1:
                raise ValueError(
                    "Stock changed during order processing."
                )

        conn.commit()

        return jsonify({
            "message": "Order placed successfully.",
            "order": {
                "order_id": order_id,
                "items": order_items,
                "total": total
            }
        }), 201

    except ValueError as error:

        conn.rollback()

        return jsonify({
            "error": str(error)
        }), 409

    except sqlite3.Error:

        conn.rollback()

        return jsonify({
            "error": "Something went wrong while placing your order."
        }), 500

    finally:
        conn.close()


# ======================================
# ADMIN DASHBOARD STATISTICS API
# ======================================

@app.route("/api/admin/stats", methods=["GET"])
def admin_stats():

    connection = get_db_connection()

    stats = connection.execute("""
        SELECT
            COUNT(*) AS total_orders,
            COALESCE(
                SUM(
                    CASE
                        WHEN status != 'Cancelled' THEN total
                        ELSE 0
                    END
                ), 0
            ) AS total_sales
        FROM orders
    """).fetchone()

    connection.close()

    return jsonify({
        "total_orders": stats["total_orders"],
        "total_sales": stats["total_sales"]
    })


# ======================================
# GET ALL ORDERS
# ======================================

@app.route("/api/orders", methods=["GET"])
def get_all_orders():

    connection = get_db_connection()

    orders = connection.execute("""
        SELECT * FROM orders
        ORDER BY created_at DESC
    """).fetchall()

    all_orders = []

    for order in orders:

        items = connection.execute("""
            SELECT * FROM order_items
            WHERE order_id = ?
        """, (order["order_id"],)).fetchall()

        all_orders.append({
            "order_id": order["order_id"],
            "customer": {
                "name": order["customer_name"],
                "email": order["customer_email"],
                "phone": order["customer_phone"],
                "address": order["customer_address"],
                "city": order["customer_city"]
            },
            "items": [
                {
                    "id": item["product_id"],
                    "name": item["product_name"],
                    "price": item["price"],
                    "quantity": item["quantity"],
                    "subtotal": item["subtotal"]
                }
                for item in items
            ],
            "total": order["total"],
            "status": order["status"],
            "created_at": order["created_at"]
        })

    connection.close()

    return jsonify({
        "total_orders": len(all_orders),
        "orders": all_orders
    })


# ======================================
# UPDATE ORDER STATUS
# ======================================

@app.route("/api/orders/<order_id>/status", methods=["PUT"])
def update_order_status(order_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data"}), 400

    status = data.get("status")

    allowed_statuses = [
        "Pending",
        "Processing",
        "Shipped",
        "Delivered",
        "Cancelled"
    ]

    if status not in allowed_statuses:
        return jsonify({"error": "Invalid order status"}), 400

    connection = get_db_connection()

    cursor = connection.execute("""
        UPDATE orders
        SET status = ?
        WHERE order_id = ?
    """, (status, order_id))

    connection.commit()

    if cursor.rowcount == 0:
        connection.close()
        return jsonify({"error": "Order not found"}), 404

    connection.close()

    return jsonify({
        "message": "Order status updated successfully",
        "order_id": order_id,
        "status": status
    }), 200


# ======================================
# GET INDIVIDUAL ORDER
# ======================================

@app.route("/api/orders/<order_id>", methods=["GET"])
def get_order(order_id):

    connection = get_db_connection()

    order = connection.execute("""
        SELECT * FROM orders
        WHERE order_id = ?
    """, (order_id,)).fetchone()

    if not order:
        connection.close()

        return jsonify({
            "error": "Order not found"
        }), 404

    items = connection.execute("""
        SELECT
            product_id AS id,
            product_name AS name,
            price,
            quantity,
            subtotal
        FROM order_items
        WHERE order_id = ?
    """, (order_id,)).fetchall()

    connection.close()

    return jsonify({
        "order_id": order["order_id"],
        "customer": {
            "name": order["customer_name"],
            "email": order["customer_email"],
            "phone": order["customer_phone"],
            "address": order["customer_address"],
            "city": order["customer_city"]
        },
        "items": [dict(item) for item in items],
        "total": order["total"],
        "status": order["status"],
        "created_at": order["created_at"]
    })


# ======================================
# SALES & REVENUE ANALYTICS API
# ======================================

@app.route("/api/admin/analytics", methods=["GET"])
def admin_analytics_api():

    connection = get_db_connection()

    # SALES SUMMARY
    summary = connection.execute("""
        SELECT
            COUNT(*) AS total_orders,

            COALESCE(SUM(
                CASE
                    WHEN status != 'Cancelled' THEN total
                    ELSE 0
                END
            ), 0) AS total_revenue,

            SUM(
                CASE
                    WHEN status = 'Delivered' THEN 1
                    ELSE 0
                END
            ) AS completed_orders

        FROM orders
    """).fetchone()

    # BEST-SELLING PRODUCTS
    best_sellers = connection.execute("""
        SELECT
            order_items.product_name,
            SUM(order_items.quantity) AS units_sold,
            SUM(order_items.subtotal) AS total_sales

        FROM order_items

        JOIN orders
            ON orders.order_id = order_items.order_id

        WHERE orders.status != 'Cancelled'

        GROUP BY order_items.product_id, order_items.product_name

        ORDER BY units_sold DESC

        LIMIT 5
    """).fetchall()

    # DAILY SALES FOR THE LAST 7 DAYS
    daily_sales = connection.execute("""
        SELECT
            date(orders.created_at) AS sale_date,
            COALESCE(SUM(orders.total), 0) AS revenue

        FROM orders

        WHERE orders.status != 'Cancelled'
        AND date(orders.created_at) >= date('now', '-6 days')

        GROUP BY date(orders.created_at)

        ORDER BY sale_date ASC
    """).fetchall()

    connection.close()

    return jsonify({
        "total_orders": summary["total_orders"],
        "total_revenue": summary["total_revenue"],
        "completed_orders": summary["completed_orders"] or 0,
        "best_sellers": [
            dict(product) for product in best_sellers
        ],
        "daily_sales": [
            dict(day) for day in daily_sales
        ]
    })


# ======================================
# RUN FLASK APPLICATION
# ======================================

if __name__ == "__main__":
    app.run(debug=True)
