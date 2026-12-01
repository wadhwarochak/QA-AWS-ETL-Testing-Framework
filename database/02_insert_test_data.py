
"""
Project : QA-AWS-ETL-Testing-Framework
Phase   : 1 - Source Data Generation
File    : 02_insert_test_data.py

Generates reproducible e-commerce test data in MySQL.

Records:
    Customers   :  5,000
    Products    :    500
    Orders      : 15,000
    Order Items : 25,000
    Payments    : 15,000

Total           : 60,500

Usage:
    python database/02_insert_test_data.py
    python database/02_insert_test_data.py --reset
"""

import argparse
import os
import random
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

import mysql.connector
from dotenv import load_dotenv
from faker import Faker


# =========================================================
# 1. CONFIGURATION
# =========================================================

load_dotenv()

SEED = 42
BATCH_SIZE = 1000

RECORD_COUNTS = {
    "customers": 5000,
    "products": 500,
    "orders": 15000,
    "order_items": 25000,
    "payments": 15000,
}

fake = Faker("en_IN")
Faker.seed(SEED)
fake.seed_instance(SEED)

rng = random.Random(SEED)


# =========================================================
# 2. DATABASE CONNECTION
# =========================================================

def get_connection():

    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "etl_source_db"),
        autocommit=False
    )


# =========================================================
# 3. HELPER FUNCTIONS
# =========================================================

def money(value):

    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def random_datetime():

    return fake.date_time_between(
        start_date=datetime(2024, 1, 1),
        end_date=datetime.now()
    )


def insert_in_batches(cursor, query, records):

    total = 0

    for start in range(0, len(records), BATCH_SIZE):

        batch = records[start:start + BATCH_SIZE]

        cursor.executemany(query, batch)

        total += len(batch)

        print(
            f"    Inserted {total:,}/{len(records):,}",
            end="\r"
        )

    if records:
        print()

    return total


def check_existing_data(cursor):

    for table in RECORD_COUNTS:

        cursor.execute(f"SELECT COUNT(*) FROM {table}")

        count = cursor.fetchone()[0]

        if count > 0:
            return True

    return False


def reset_tables(cursor):

    print("\nResetting existing source data...")

    cursor.execute("SET FOREIGN_KEY_CHECKS = 0")

    try:

        for table in [
            "payments",
            "order_items",
            "orders",
            "products",
            "customers"
        ]:

            cursor.execute(f"TRUNCATE TABLE {table}")

    finally:

        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

    print("Existing data cleared successfully.")


# =========================================================
# 4. GENERATE CUSTOMERS
# =========================================================

def generate_customers():

    print("\n[1/5] Generating customers...")

    records = []

    cities = [
        ("Ambala", "Haryana"),
        ("Chandigarh", "Chandigarh"),
        ("Patiala", "Punjab"),
        ("Mohali", "Punjab"),
        ("Delhi", "Delhi"),
        ("Mumbai", "Maharashtra"),
        ("Pune", "Maharashtra"),
        ("Bengaluru", "Karnataka"),
        ("Hyderabad", "Telangana"),
        ("Jaipur", "Rajasthan"),
    ]

    for customer_id in range(
        1, RECORD_COUNTS["customers"] + 1
    ):

        first_name = fake.first_name()
        last_name = fake.last_name()

        email = f"customer{customer_id}@example.com"

        city, state = rng.choice(cities)

        records.append((
            first_name,
            last_name,
            email,
            fake.numerify("9#########"),
            city,
            state,
            "India",
            random_datetime()
        ))

    return records


# =========================================================
# 5. GENERATE PRODUCTS
# =========================================================

def generate_products():

    print("\n[2/5] Generating products...")

    categories = [
        "Electronics",
        "Clothing",
        "Home & Kitchen",
        "Books",
        "Sports",
        "Accessories",
        "Beauty",
        "Furniture",
    ]

    records = []

    for product_id in range(
        1, RECORD_COUNTS["products"] + 1
    ):

        category = rng.choice(categories)

        records.append((
            f"{category} Product {product_id}",
            category,
            money(rng.uniform(100, 50000)),
            rng.randint(0, 1000),
            rng.choice([True, True, True, False])
        ))

    return records


# =========================================================
# 6. GENERATE ORDERS AND ORDER ITEMS
# =========================================================

def generate_orders_and_items():

    print("\n[3/5] Generating orders and order items...")

    customer_count = RECORD_COUNTS["customers"]
    product_count = RECORD_COUNTS["products"]

    order_count = RECORD_COUNTS["orders"]

    orders = []
    order_items = []

    order_totals = {}

    # Exactly 25,000 order items:
    # 10,000 orders have 2 items.
    # 5,000 orders have 1 item.

    two_item_orders = set(
        rng.sample(
            range(1, order_count + 1),
            10000
        )
    )

    for order_id in range(1, order_count + 1):

        customer_id = rng.randint(1, customer_count)

        order_date = random_datetime()

        item_count = (
            2 if order_id in two_item_orders else 1
        )

        total_amount = Decimal("0.00")

        selected_products = rng.sample(
            range(1, product_count + 1),
            item_count
        )

        for product_id in selected_products:

            quantity = rng.randint(1, 5)

            unit_price = money(
                rng.uniform(100, 10000)
            )

            discount_percent = rng.choice(
                [0, 0, 0, 5, 10, 15, 20]
            )

            gross_amount = money(
                quantity * unit_price
            )

            discount = money(
                gross_amount *
                Decimal(discount_percent) / Decimal("100")
            )

            line_total = money(
                gross_amount - discount
            )

            total_amount += line_total

            order_items.append((
                order_id,
                product_id,
                quantity,
                unit_price,
                discount,
                line_total
            ))

        total_amount = money(total_amount)

        order_totals[order_id] = total_amount

        orders.append((
            customer_id,
            order_date,
            rng.choice([
                "PLACED",
                "PROCESSING",
                "SHIPPED",
                "DELIVERED",
                "CANCELLED"
            ]),
            total_amount
        ))

    assert len(orders) == 15000

    assert len(order_items) == 25000

    return orders, order_items, order_totals


# =========================================================
# 7. GENERATE PAYMENTS
# =========================================================

def generate_payments(order_totals):

    print("\n[4/5] Generating payments...")

    payment_methods = [
        "UPI",
        "CREDIT_CARD",
        "DEBIT_CARD",
        "NET_BANKING",
        "COD"
    ]

    payment_records = []

    for order_id, amount in order_totals.items():

        payment_records.append((
            order_id,
            random_datetime(),
            rng.choice(payment_methods),
            rng.choice([
                "SUCCESS",
                "SUCCESS",
                "SUCCESS",
                "PENDING",
                "FAILED"
            ]),
            amount,
            f"TXN-{order_id:08d}"
        ))

    assert len(payment_records) == RECORD_COUNTS["payments"]

    return payment_records


# =========================================================
# 8. INSERT DATA INTO MYSQL
# =========================================================

def load_data(connection, reset=False):

    cursor = connection.cursor()

    try:

        if check_existing_data(cursor):

            if not reset:

                raise RuntimeError(
                    "Source tables already contain data. "
                    "Use --reset to regenerate the dataset."
                )

            reset_tables(cursor)

        print("\nStarting data insertion...")

        # -------------------------------------------------
        # CUSTOMERS
        # -------------------------------------------------

        customer_records = generate_customers()

        inserted = insert_in_batches(
            cursor,
            """
            INSERT INTO customers
            (
                first_name,
                last_name,
                email,
                phone,
                city,
                state,
                country,
                registration_date
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            customer_records
        )

        print(f"Customers inserted: {inserted:,}")

        # -------------------------------------------------
        # PRODUCTS
        # -------------------------------------------------

        product_records = generate_products()

        inserted = insert_in_batches(
            cursor,
            """
            INSERT INTO products
            (
                product_name,
                category,
                price,
                stock_quantity,
                is_active
            )
            VALUES (%s,%s,%s,%s,%s)
            """,
            product_records
        )

        print(f"Products inserted: {inserted:,}")

        # -------------------------------------------------
        # ORDERS AND ORDER ITEMS
        # -------------------------------------------------

        order_records, item_records, order_totals = (
            generate_orders_and_items()
        )

        inserted = insert_in_batches(
            cursor,
            """
            INSERT INTO orders
            (
                customer_id,
                order_date,
                order_status,
                total_amount
            )
            VALUES (%s,%s,%s,%s)
            """,
            order_records
        )

        print(f"Orders inserted: {inserted:,}")

        inserted = insert_in_batches(
            cursor,
            """
            INSERT INTO order_items
            (
                order_id,
                product_id,
                quantity,
                unit_price,
                discount,
                line_total
            )
            VALUES (%s,%s,%s,%s,%s,%s)
            """,
            item_records
        )

        print(f"Order items inserted: {inserted:,}")

        # -------------------------------------------------
        # PAYMENTS
        # -------------------------------------------------

        payment_records = generate_payments(order_totals)

        inserted = insert_in_batches(
            cursor,
            """
            INSERT INTO payments
            (
                order_id,
                payment_date,
                payment_method,
                payment_status,
                amount,
                transaction_reference
            )
            VALUES (%s,%s,%s,%s,%s,%s)
            """,
            payment_records
        )

        print(f"Payments inserted: {inserted:,}")

        # -------------------------------------------------
        # COMMIT
        # -------------------------------------------------

        connection.commit()

        print("\n========================================")
        print("DATA GENERATION COMPLETED SUCCESSFULLY")
        print("========================================")

        for table, count in RECORD_COUNTS.items():

            print(f"{table:<20}: {count:,}")

        print("----------------------------------------")

        print(
            f"{'TOTAL RECORDS':<20}: "
            f"{sum(RECORD_COUNTS.values()):,}"
        )

        print("Transaction committed successfully.")

    except Exception:

        connection.rollback()

        print("\nERROR: Data generation failed.")

        print("Transaction rolled back.")

        raise

    finally:

        cursor.close()


# =========================================================
# 9. MAIN
# =========================================================

def main():

    parser = argparse.ArgumentParser(
        description="Generate ETL source test data."
    )

    parser.add_argument(
        "--reset",
        action="store_true",
        help="Clear existing source tables before generating data."
    )

    args = parser.parse_args()

    connection = None

    try:

        print("\n========================================")
        print("QA AWS ETL TESTING FRAMEWORK")
        print("SOURCE DATA GENERATOR")
        print("========================================")

        connection = get_connection()

        print("\nMySQL connection successful.")

        load_data(
            connection,
            reset=args.reset
        )

    except Exception as error:

        print(f"\nExecution failed: {error}")

        raise SystemExit(1)

    finally:

        if connection and connection.is_connected():

            connection.close()

            print("\nMySQL connection closed.")


if __name__ == "__main__":

    main()
