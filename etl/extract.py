
"""
Project: QA-AWS-ETL-Testing-Framework
Phase: 2 - Python ETL Pipeline
Module: Extract

Purpose:
    1. Connect to MySQL source database.
    2. Extract all five source tables.
    3. Generate CSV files using batch fetching.
    4. Upload CSV files to AWS S3.
    5. Generate an extraction summary.

Usage:
    python etl/extract.py
"""

import os
import csv
import sys
from pathlib import Path
from datetime import datetime, timezone

import mysql.connector
import boto3
from dotenv import load_dotenv


# =========================================================
# 1. PROJECT CONFIGURATION
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

TABLES = [
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
]

BATCH_SIZE = 5000

RUN_ID = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%SZ"
)

EXTRACT_DATE = datetime.now(timezone.utc).strftime(
    "%Y-%m-%d"
)

LOCAL_OUTPUT_DIR = (
    PROJECT_ROOT / "data" / "extracted" / RUN_ID
)

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

S3_BUCKET = os.getenv("S3_BUCKET")

S3_RAW_PREFIX = os.getenv(
    "S3_RAW_PREFIX", "raw"
)


# =========================================================
# 2. VALIDATE CONFIGURATION
# =========================================================

def validate_configuration():

    required_variables = [
        "MYSQL_HOST",
        "MYSQL_USER",
        "MYSQL_DATABASE",
        "S3_BUCKET"
    ]

    missing = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing:

        raise ValueError(
            f"Missing environment variables: {missing}"
        )


# =========================================================
# 3. MYSQL CONNECTION
# =========================================================

def get_mysql_connection():

    print("\nConnecting to MySQL...")

    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE"),
        autocommit=False
    )

    print("MySQL connection successful.")

    return connection


# =========================================================
# 4. AWS S3 CONNECTION
# =========================================================

def get_s3_client():

    print("\nInitializing AWS S3 client...")

    client = boto3.client(
        "s3",
        region_name=AWS_REGION
    )

    # Verify bucket access
    client.head_bucket(
        Bucket=S3_BUCKET
    )

    print(f"S3 bucket accessible: {S3_BUCKET}")

    return client


# =========================================================
# 5. EXTRACT TABLE TO CSV
# =========================================================

def extract_table(connection, table_name):

    print(f"\nExtracting table: {table_name}")

    LOCAL_OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = (
        LOCAL_OUTPUT_DIR / f"{table_name}.csv"
    )

    cursor = connection.cursor()

    total_records = 0

    try:

        cursor.execute(
            f"SELECT * FROM `{table_name}`"
        )

        column_names = [
            column[0]
            for column in cursor.description
        ]

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as csv_file:

            writer = csv.writer(csv_file)

            # Write CSV header
            writer.writerow(column_names)

            while True:

                rows = cursor.fetchmany(BATCH_SIZE)

                if not rows:
                    break

                writer.writerows(rows)

                total_records += len(rows)

                print(
                    f"    Extracted "
                    f"{total_records:,} records",
                    end="\r"
                )

        print(
            f"\nExtraction completed: "
            f"{table_name} ({total_records:,} records)"
        )

        return file_path, total_records

    finally:

        cursor.close()


# =========================================================
# 6. UPLOAD CSV TO S3
# =========================================================

def upload_to_s3(
    s3_client,
    file_path,
    table_name
):

    s3_key = (
        f"{S3_RAW_PREFIX}/{table_name}/"
        f"extract_date={EXTRACT_DATE}/"
        f"{RUN_ID}_{table_name}.csv"
    )

    print(f"Uploading {table_name} to S3...")

    s3_client.upload_file(
        str(file_path),
        S3_BUCKET,
        s3_key
    )

    print(
        f"Upload successful: "
        f"s3://{S3_BUCKET}/{s3_key}"
    )

    return s3_key


# =========================================================
# 7. EXECUTE EXTRACTION PIPELINE
# =========================================================

def run_extraction():

    connection = None
    s3_client = None

    summary = []

    try:

        validate_configuration()

        print("\n======================================")
        print("AWS ETL TESTING FRAMEWORK")
        print("MYSQL TO S3 EXTRACTION")
        print("======================================")

        connection = get_mysql_connection()

        s3_client = get_s3_client()

        for table_name in TABLES:

            file_path, record_count = extract_table(
                connection,
                table_name
            )

            s3_key = upload_to_s3(
                s3_client,
                file_path,
                table_name
            )

            summary.append({
                "table": table_name,
                "records": record_count,
                "file": str(file_path),
                "s3_key": s3_key,
                "status": "SUCCESS"
            })

        # Commit read transaction
        connection.commit()

        print("\n======================================")
        print("EXTRACTION SUMMARY")
        print("======================================")

        total_records = 0

        for item in summary:

            print(
                f"{item['table']:<15} "
                f"{item['records']:>10,} "
                f"{item['status']}"
            )

            total_records += item["records"]

        print("--------------------------------------")

        print(f"TOTAL RECORDS: {total_records:,}")

        print("\nALL TABLES EXTRACTED SUCCESSFULLY")

        print(f"Run ID: {RUN_ID}")

    except Exception:

        print("\nEXTRACTION PIPELINE FAILED.")

        raise

    finally:

        if connection and connection.is_connected():

            connection.close()

            print("\nMySQL connection closed.")


# =========================================================
# 8. MAIN
# =========================================================

if __name__ == "__main__":

    try:

        run_extraction()

    except Exception as error:

        print(f"\nERROR: {error}")

        sys.exit(1)
