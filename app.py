
from flask import Flask, request, redirect, url_for, render_template_string
from database import connect_db, create_table

app = Flask(__name__)
create_table()

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Inventory Pro Dashboard</title>

    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            color: #1e293b;
        }

        .sidebar {
            width: 230px;
            height: 100vh;
            position: fixed;
            background: #172554;
            color: white;
            padding: 30px 20px;
        }

        .sidebar h2 {
            margin-bottom: 40px;
        }

        .sidebar p {
            padding: 14px;
            background: #263b72;
            border-radius: 8px;
        }

        .main {
            margin-left: 230px;
            padding: 30px;
        }

        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
        }

        .header h1 {
            margin: 0;
            color: #172554;
        }

        .dashboard {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }

        .card {
            background: white;
            padding: 24px;
            border-radius: 12px;
            box-shadow: 0 3px 12px rgba(0,0,0,0.05);
        }

        .card h3 {
            color: #64748b;
            font-size: 14px;
        }

        .card p {
            font-size: 25px;
            font-weight: bold;
            color: #172554;
            overflow-wrap: anywhere;
        }

        .section {
            background: white;
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 25px;
            box-shadow: 0 3px 12px rgba(0,0,0,0.04);
        }

        input {
            padding: 12px;
            margin: 6px;
            border: 1px solid #cbd5e1;
            border-radius: 7px;
        }

        button {
            padding: 12px 18px;
            background: #2563eb;
            color: white;
            border: none;
            border-radius: 7px;
            cursor: pointer;
        }

        button:hover {
            background: #1d4ed8;
        }

        .search-form {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            min-width: 650px;
        }

        th, td {
            padding: 15px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }

        th {
            background: #172554;
            color: white;
        }

        .table-container {
            overflow-x: auto;
        }

        .status {
            color: #15803d;
            font-weight: bold;
        }

        .low {
            color: #dc2626;
            font-weight: bold;
        }

        .edit {
            background: #15803d;
            color: white;
            padding: 8px 12px;
            text-decoration: none;
            border-radius: 5px;
        }

        .delete {
            background: #dc2626;
            padding: 8px 12px;
        }

        .action-form {
            display: inline;
            margin: 0;
            padding: 0;
        }

        @media (max-width: 1000px) {
            .dashboard {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        @media (max-width: 650px) {
            .sidebar {
                display: none;
            }

            .main {
                margin-left: 0;
                padding: 15px;
            }

            .dashboard {
                grid-template-columns: 1fr;
            }

            .header {
                flex-direction: column;
                align-items: flex-start;
                gap: 10px;
            }
        }
    </style>
</head>

<body>

<div class="sidebar">
    <h2>Inventory Pro</h2>
    <p>Dashboard</p>
    <p>Products</p>
    <p>Stock Management</p>
</div>

<div class="main">

    <div class="header">
        <h1>Inventory Dashboard</h1>
        <p>Product Management System</p>
    </div>

    <div class="dashboard">

        <div class="card">
            <h3>Total Products</h3>
            <p>{{ total_products }}</p>
        </div>

        <div class="card">
            <h3>Total Stock Quantity</h3>
            <p>{{ total_quantity }}</p>
        </div>

        <div class="card">
            <h3>Inventory Value</h3>
            <p>₹{{ "%.2f"|format(total_value) }}</p>
        </div>

        <div class="card">
            <h3>Low Stock Products</h3>
            <p>{{ low_stock }}</p>
        </div>

    </div>

    <div class="section">
        <h2>Add New Product</h2>

        <form method="POST" action="/add">
            <input name="name" placeholder="Product Name" required>
            <input name="category" placeholder="Category" required>
            <input name="quantity" type="number" min="0"
                   placeholder="Quantity" required>
            <input name="price" type="number" min="0" step="0.01"
                   placeholder="Price" required>

            <button type="submit">+ Add Product</button>
        </form>
    </div>

    <div class="section">
        <h2>Search Products</h2>

        <form method="GET" action="/" class="search-form">
            <input name="search"
                   placeholder="Search name or category"
                   value="{{ search }}">

            <button type="submit">Search</button>
            <a href="/">Show All</a>
        </form>
    </div>

    <div class="section">
        <h2>Product Inventory</h2>

        <div class="table-container">
            <table>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Category</th>
                    <th>Quantity</th>
                    <th>Price</th>
                    <th>Status</th>
                    <th>Actions</th>
                </tr>

                {% for product in products %}
                <tr>
                    <td>{{ product['id'] }}</td>
                    <td>{{ product['name'] }}</td>
                    <td>{{ product['category'] }}</td>
                    <td>{{ product['quantity'] }}</td>
                    <td>₹{{ "%.2f"|format(product['price']) }}</td>

                    <td>
                        {% if product['quantity'] <= 5 %}
                            <span class="low">Low Stock</span>
                        {% else %}
                            <span class="status">In Stock</span>
                        {% endif %}
                    </td>

                    <td>
                        <a class="edit"
                           href="{{ url_for('edit_product', product_id=product['id']) }}">
                           Edit
                        </a>

                        <form class="action-form" method="POST"
                              action="{{ url_for('delete_product', product_id=product['id']) }}">
                            <button class="delete" type="submit">
                                Delete
                            </button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </table>
        </div>

        {% if not products %}
            <p>No products found.</p>
        {% endif %}
    </div>

</div>

</body>
</html>
"""

EDIT_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Edit Product</title>
</head>
<body>
    <h1>Edit Product</h1>

    <form method="POST">
        <input name="name" value="{{ product['name'] }}" required>
        <input name="category" value="{{ product['category'] }}" required>
        <input name="quantity" type="number" min="0"
               value="{{ product['quantity'] }}" required>
        <input name="price" type="number" min="0" step="0.01"
               value="{{ product['price'] }}" required>

        <button type="submit">Update Product</button>
    </form>

    <p><a href="/">Back to Dashboard</a></p>
</body>
</html>
"""


@app.route("/")
def home():
    search = request.args.get("search", "").strip()

    connection = connect_db()

    stats = connection.execute("""
        SELECT
            COUNT(*) AS total_products,
            COALESCE(SUM(quantity), 0) AS total_quantity,
            COALESCE(SUM(quantity * price), 0) AS total_value,
            COALESCE(SUM(
                CASE WHEN quantity <= 5 THEN 1 ELSE 0 END
            ), 0) AS low_stock
        FROM products
    """).fetchone()

    if search:
        products = connection.execute("""
            SELECT * FROM products
            WHERE name LIKE ? OR category LIKE ?
            ORDER BY id DESC
        """, (f"%{search}%", f"%{search}%")).fetchall()
    else:
        products = connection.execute(
            "SELECT * FROM products ORDER BY id DESC"
        ).fetchall()

    connection.close()

    return render_template_string(
        HTML,
        products=products,
        search=search,
        total_products=stats["total_products"],
        total_quantity=stats["total_quantity"],
        total_value=stats["total_value"],
        low_stock=stats["low_stock"]
    )


@app.route("/add", methods=["POST"])
def add_product():
    try:
        name = request.form["name"].strip()
        category = request.form["category"].strip()
        quantity = int(request.form["quantity"])
        price = float(request.form["price"])

        if not name or not category or quantity < 0 or price < 0:
            return "Invalid product details", 400

    except (ValueError, KeyError):
        return "Please enter valid product details", 400

    connection = connect_db()

    connection.execute("""
        INSERT INTO products (name, category, quantity, price)
        VALUES (?, ?, ?, ?)
    """, (name, category, quantity, price))

    connection.commit()
    connection.close()

    return redirect(url_for("home"))


@app.route("/edit/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):
    connection = connect_db()

    product = connection.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()

    if product is None:
        connection.close()
        return "Product not found", 404

    if request.method == "POST":
        try:
            name = request.form["name"].strip()
            category = request.form["category"].strip()
            quantity = int(request.form["quantity"])
            price = float(request.form["price"])

            if not name or not category or quantity < 0 or price < 0:
                connection.close()
                return "Invalid product details", 400

        except (ValueError, KeyError):
            connection.close()
            return "Please enter valid product details", 400

        connection.execute("""
            UPDATE products
            SET name = ?, category = ?, quantity = ?, price = ?
            WHERE id = ?
        """, (name, category, quantity, price, product_id))

        connection.commit()
        connection.close()

        return redirect(url_for("home"))

    connection.close()

    return render_template_string(EDIT_HTML, product=product)


@app.route("/delete/<int:product_id>", methods=["POST"])
def delete_product(product_id):
    connection = connect_db()

    connection.execute(
        "DELETE FROM products WHERE id = ?", (product_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
