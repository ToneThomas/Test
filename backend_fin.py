import psycopg2

def connect_db():
    """Establishes a connection to the PostgreSQL database."""
    return psycopg2.connect(
        host="localhost",
        database="db_supplychain",
        user="postgres",
        password="Nayanstone"
    )

def create_tables():
    """Creates the necessary tables for the supply chain application."""
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                sku VARCHAR(50) UNIQUE NOT NULL,
                stock_quantity INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                customer_name VARCHAR(255) NOT NULL,
                order_date DATE DEFAULT CURRENT_DATE
            );
            CREATE TABLE IF NOT EXISTS order_items (
                id SERIAL PRIMARY KEY,
                order_id INTEGER REFERENCES orders(id),
                product_id INTEGER REFERENCES products(id),
                quantity INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS shipments (
                id SERIAL PRIMARY KEY,
                order_id INTEGER REFERENCES orders(id),
                shipment_status VARCHAR(50) NOT NULL
            );
        """)
        conn.commit()
    except Exception as e:
        print(f"Error creating tables: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

# CRUD Operations

def add_product(name, sku, stock_quantity):
    """Adds a new product to the inventory."""
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO products (name, sku, stock_quantity) VALUES (%s, %s, %s)",
            (name, sku, stock_quantity)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding product: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def get_all_products():
    """Fetches all products from the database."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY name")
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return products

def update_stock(product_id, quantity):
    """Updates the stock level of a product."""
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE products SET stock_quantity = %s WHERE id = %s",
            (quantity, product_id)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error updating stock: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def add_order(customer_name, items):
    """Adds a new order and its items."""
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO orders (customer_name) VALUES (%s) RETURNING id", (customer_name,))
        order_id = cursor.fetchone()[0]
        for item in items:
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity) VALUES (%s, %s, %s)",
                (order_id, item['product_id'], item['quantity'])
            )
            # Update stock
            cursor.execute(
                "UPDATE products SET stock_quantity = stock_quantity - %s WHERE id = %s",
                (item['quantity'], item['product_id'])
            )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding order: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def get_all_orders():
    """Fetches all orders with customer names and order dates."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders ORDER BY order_date DESC")
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return orders

def get_order_details(order_id):
    """Fetches details of a specific order, including product names."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            p.name, oi.quantity
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = %s
    """, (order_id,))
    details = cursor.fetchall()
    cursor.close()
    conn.close()
    return details

def add_shipment(order_id, status):
    """Adds a new shipment for an order."""
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO shipments (order_id, shipment_status) VALUES (%s, %s)",
            (order_id, status)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding shipment: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def get_all_shipments():
    """Fetches all shipments with order details."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            s.id, s.shipment_status, o.customer_name, o.order_date
        FROM shipments s
        JOIN orders o ON s.order_id = o.id
        ORDER BY o.order_date DESC
    """)
    shipments = cursor.fetchall()
    cursor.close()
    conn.close()
    return shipments

# Business Insights 📈

def get_business_insights():
    """Provides key business insights using aggregate functions."""
    conn = connect_db()
    cursor = conn.cursor()
    insights = {}
    try:
        # Total number of products
        cursor.execute("SELECT COUNT(*) FROM products")
        insights['total_products'] = cursor.fetchone()[0]

        # Total stock quantity across all products
        cursor.execute("SELECT SUM(stock_quantity) FROM products")
        insights['total_stock'] = cursor.fetchone()[0] or 0

        # Average stock quantity per product
        cursor.execute("SELECT AVG(stock_quantity) FROM products")
        insights['avg_stock_per_product'] = round(cursor.fetchone()[0], 2) if cursor.fetchone()[0] is not None else 0

        # Most stocked product (MIN and MAX)
        cursor.execute("SELECT name, stock_quantity FROM products ORDER BY stock_quantity DESC LIMIT 1")
        insights['most_stocked_product'] = cursor.fetchone()

        # Least stocked product (MIN and MAX)
        cursor.execute("SELECT name, stock_quantity FROM products ORDER BY stock_quantity ASC LIMIT 1")
        insights['least_stocked_product'] = cursor.fetchone()

        # Total number of orders
        cursor.execute("SELECT COUNT(*) FROM orders")
        insights['total_orders'] = cursor.fetchone()[0]

    except Exception as e:
        print(f"Error fetching insights: {e}")
    finally:
        cursor.close()
        conn.close()
    return insights

def get_low_stock_alerts(threshold=10):
    """Fetches products with stock levels below a specified threshold."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name, sku, stock_quantity FROM products WHERE stock_quantity <= %s", (threshold,))
    low_stock_items = cursor.fetchall()
    cursor.close()
    conn.close()
    return low_stock_items