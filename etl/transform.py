
"""
Project : QA-AWS-ETL-Testing-Framework
Phase   : 2 - Python ETL Pipeline
Module  : Transform

Purpose:
    1. Read extracted MySQL CSV files.
    2. Apply standardization rules.
    3. Calculate derived financial columns.
    4. Preserve financial precision using Decimal.
    5. Generate processed Parquet files.

Usage:
    python etl/transform.py

    python etl/transform.py --run-id 20261201T084425Z
"""

import argparse
import sys
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd


# =========================================================
# 1. CONFIGURATION
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

EXTRACTED_DIR = PROJECT_ROOT / "data" / "extracted"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

TABLES = [
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
]

REQUIRED_COLUMNS = {
    "customers": [
        "customer_id", "first_name", "last_name",
        "email", "phone", "city", "state", "country",
        "registration_date", "updated_at"
    ],
    "products": [
        "product_id", "product_name", "category",
        "price", "stock_quantity", "is_active",
        "created_at", "updated_at"
    ],
    "orders": [
        "order_id", "customer_id", "order_date",
        "order_status", "total_amount",
        "created_at", "updated_at"
    ],
    "order_items": [
        "order_item_id", "order_id", "product_id",
        "quantity", "unit_price", "discount",
        "line_total"
    ],
    "payments": [
        "payment_id", "order_id", "payment_date",
        "payment_method", "payment_status",
        "amount", "transaction_reference",
        "created_at"
    ]
}


# =========================================================
# 2. HELPER FUNCTIONS
# =========================================================

def to_decimal(value):

    if pd.isna(value):
        return None

    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def normalize_text(series):

    return series.astype("string").str.strip()


def standardize_datetime(df, columns):

    for column in columns:

        if column in df.columns:

            df[column] = pd.to_datetime(
                df[column],
                errors="raise"
            )

    return df


def validate_columns(df, table_name):

    expected = set(REQUIRED_COLUMNS[table_name])

    actual = set(df.columns)

    missing = expected - actual

    if missing:

        raise ValueError(
            f"{table_name}: Missing columns: {sorted(missing)}"
        )


def validate_row_count(source_df, target_df, table_name):

    source_count = len(source_df)

    target_count = len(target_df)

    if source_count != target_count:

        raise ValueError(
            f"{table_name}: Row count mismatch. "
            f"Source={source_count}, "
            f"Target={target_count}"
        )


# =========================================================
# 3. CUSTOMER TRANSFORMATION
# =========================================================

def transform_customers(df):

    print("    Transforming customers...")

    df["first_name"] = normalize_text(df["first_name"])

    df["last_name"] = normalize_text(df["last_name"])

    df["email"] = (
        normalize_text(df["email"])
        .str.lower()
    )

    for column in ["phone", "city", "state", "country"]:

        df[column] = normalize_text(df[column])

    df = standardize_datetime(
        df,
        ["registration_date", "updated_at"]
    )

    return df


# =========================================================
# 4. PRODUCT TRANSFORMATION
# =========================================================

def transform_products(df):

    print("    Transforming products...")

    df["product_name"] = (
        normalize_text(df["product_name"])
    )

    df["category"] = (
        normalize_text(df["category"])
        .str.title()
    )

    df["price"] = df["price"].map(to_decimal)

    df["stock_quantity"] = pd.to_numeric(
        df["stock_quantity"],
        errors="raise"
    ).astype("int64")

    df["is_active"] = (
        df["is_active"]
        .astype("int64")
        .astype("bool")
    )

    df = standardize_datetime(
        df,
        ["created_at", "updated_at"]
    )

    return df


# =========================================================
# 5. ORDER TRANSFORMATION
# =========================================================

def transform_orders(df):

    print("    Transforming orders...")

    df["order_status"] = (
        normalize_text(df["order_status"])
        .str.upper()
    )

    df["total_amount"] = (
        df["total_amount"].map(to_decimal)
    )

    df = standardize_datetime(
        df,
        ["order_date", "created_at", "updated_at"]
    )

    return df


# =========================================================
# 6. ORDER ITEM TRANSFORMATION
# =========================================================

def transform_order_items(df):

    print("    Transforming order items...")

    df["quantity"] = pd.to_numeric(
        df["quantity"],
        errors="raise"
    ).astype("int64")

    df["unit_price"] = (
        df["unit_price"].map(to_decimal)
    )

    df["discount"] = (
        df["discount"].map(to_decimal)
    )

    df["line_total"] = (
        df["line_total"].map(to_decimal)
    )

    # Gross amount before discount
    df["gross_amount"] = df.apply(
        lambda row: to_decimal(
            Decimal(row["quantity"]) *
            row["unit_price"]
        ),
        axis=1
    )

    # Net amount after discount
    df["net_amount"] = df.apply(
        lambda row: to_decimal(
            row["gross_amount"] -
            row["discount"]
        ),
        axis=1
    )

    return df


# =========================================================
# 7. PAYMENT TRANSFORMATION
# =========================================================

def transform_payments(df):

    print("    Transforming payments...")

    df["payment_method"] = (
        normalize_text(df["payment_method"])
        .str.upper()
    )

    df["payment_status"] = (
        normalize_text(df["payment_status"])
        .str.upper()
    )

    df["transaction_reference"] = (
        normalize_text(df["transaction_reference"])
    )

    df["amount"] = df["amount"].map(to_decimal)

    df = standardize_datetime(
        df,
        ["payment_date", "created_at"]
    )

    return df


# =========================================================
# 8. TRANSFORMATION DISPATCHER
# =========================================================

TRANSFORM_FUNCTIONS = {
    "customers": transform_customers,
    "products": transform_products,
    "orders": transform_orders,
    "order_items": transform_order_items,
    "payments": transform_payments
}


# =========================================================
# 9. PROCESS INDIVIDUAL TABLE
# =========================================================

def process_table(table_name, input_dir, output_dir):

    print(f"\nProcessing table: {table_name}")

    source_file = input_dir / f"{table_name}.csv"

    target_file = output_dir / f"{table_name}.parquet"

    if not source_file.exists():

        raise FileNotFoundError(
            f"Source file not found: {source_file}"
        )

    # Read raw CSV
    source_df = pd.read_csv(
        source_file,
        dtype={
            "email": "string",
            "phone": "string",
            "transaction_reference": "string"
        }
    )

    source_count = len(source_df)

    validate_columns(source_df, table_name)

    # Apply transformation
    transform_function = TRANSFORM_FUNCTIONS[table_name]

    target_df = transform_function(source_df.copy())

    # Validate record count
    validate_row_count(
        source_df,
        target_df,
        table_name
    )

    # Save as Parquet
    target_df.to_parquet(
        target_file,
        engine="pyarrow",
        index=False
    )

    print(f"    Source records : {source_count:,}")

    print(f"    Target records : {len(target_df):,}")

    print(f"    Output file    : {target_file.name}")

    print(f"    File size      : {target_file.stat().st_size:,} bytes")

    return source_count


# =========================================================
# 10. EXECUTE TRANSFORMATION PIPELINE
# =========================================================

def run_transformation(run_id):

    input_dir = EXTRACTED_DIR / run_id

    output_dir = PROCESSED_DIR / run_id

    if not input_dir.exists():

        raise FileNotFoundError(
            f"Extraction directory not found: {input_dir}"
        )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\n======================================")

    print("AWS ETL TESTING FRAMEWORK")

    print("DATA TRANSFORMATION")

    print("======================================")

    summary = []

    total_records = 0

    for table_name in TABLES:

        count = process_table(
            table_name,
            input_dir,
            output_dir
        )

        summary.append((table_name, count))

        total_records += count

    print("\n======================================")

    print("TRANSFORMATION SUMMARY")

    print("======================================")

    for table_name, count in summary:

        print(
            f"{table_name:<15} "
            f"{count:>10,} SUCCESS"
        )

    print("--------------------------------------")

    print(f"TOTAL RECORDS: {total_records:,}")

    print(f"RUN ID: {run_id}")

    print("\nALL TRANSFORMATIONS COMPLETED SUCCESSFULLY")


# =========================================================
# 11. MAIN
# =========================================================

def main():

    parser = argparse.ArgumentParser(
        description="Transform extracted MySQL CSV files."
    )

    parser.add_argument(
        "--run-id",
        required=True,
        help="Extraction run ID to transform."
    )

    args = parser.parse_args()

    run_transformation(args.run_id)


if __name__ == "__main__":

    try:

        main()

    except Exception as error:

        print(f"\nTRANSFORMATION FAILED: {error}")

        sys.exit(1)
