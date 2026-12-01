
"""
Project : QA-AWS-ETL-Testing-Framework
Phase   : 2 - Python ETL Pipeline
Module  : Load

Purpose:
    1. Read locally generated Parquet files.
    2. Upload processed datasets to AWS S3.
    3. Verify uploaded object size.
    4. Generate an upload summary.

Usage:
    python etl/load.py --run-id 20261201T084425Z
"""

import argparse
import os
import sys

from pathlib import Path
from datetime import datetime

import boto3
from dotenv import load_dotenv


# =========================================================
# 1. CONFIGURATION
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

TABLES = [
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
]

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

S3_BUCKET = os.getenv("S3_BUCKET")

S3_PROCESSED_PREFIX = "processed"


# =========================================================
# 2. VALIDATE CONFIGURATION
# =========================================================

def validate_configuration():

    if not S3_BUCKET:

        raise ValueError(
            "S3_BUCKET is missing from .env"
        )


# =========================================================
# 3. INITIALIZE S3 CLIENT
# =========================================================

def get_s3_client():

    print("\nInitializing AWS S3 client...")

    client = boto3.client(
        "s3",
        region_name=AWS_REGION
    )

    client.head_bucket(
        Bucket=S3_BUCKET
    )

    print(f"S3 bucket accessible: {S3_BUCKET}")

    return client


# =========================================================
# 4. UPLOAD PARQUET FILE
# =========================================================

def upload_file(
    s3_client,
    file_path,
    table_name,
    run_id
):

    file_size = file_path.stat().st_size

    extract_date = datetime.strptime(
        run_id,
        "%Y%m%dT%H%M%SZ"
    ).strftime("%Y-%m-%d")

    s3_key = (
        f"{S3_PROCESSED_PREFIX}/{table_name}/"
        f"extract_date={extract_date}/"
        f"{run_id}_{table_name}.parquet"
    )

    print(f"\nUploading {table_name}...")

    s3_client.upload_file(
        str(file_path),
        S3_BUCKET,
        s3_key,
        ExtraArgs={
            "ContentType": "application/vnd.apache.parquet"
        }
    )

    # Verify uploaded object
    response = s3_client.head_object(
        Bucket=S3_BUCKET,
        Key=s3_key
    )

    uploaded_size = response["ContentLength"]

    if uploaded_size != file_size:

        raise RuntimeError(
            f"{table_name}: File size mismatch. "
            f"Local={file_size}, "
            f"S3={uploaded_size}"
        )

    print("Upload successful.")
    print(f"S3 Key: {s3_key}")
    print(f"File size: {uploaded_size:,} bytes")
    print("S3 verification: PASSED")

    return {
        "table": table_name,
        "file_size": uploaded_size,
        "s3_key": s3_key,
        "status": "SUCCESS"
    }


# =========================================================
# 5. EXECUTE LOAD PIPELINE
# =========================================================

def run_load(run_id):

    validate_configuration()

    input_dir = PROCESSED_DIR / run_id

    if not input_dir.exists():

        raise FileNotFoundError(
            f"Processed directory not found: {input_dir}"
        )

    print("\n======================================")
    print("AWS ETL TESTING FRAMEWORK")
    print("PROCESSED DATA LOAD")
    print("======================================")

    s3_client = get_s3_client()

    summary = []

    for table_name in TABLES:

        file_path = (
            input_dir / f"{table_name}.parquet"
        )

        if not file_path.exists():

            raise FileNotFoundError(
                f"Missing Parquet file: {file_path}"
            )

        result = upload_file(
            s3_client,
            file_path,
            table_name,
            run_id
        )

        summary.append(result)

    print("\n======================================")
    print("LOAD SUMMARY")
    print("======================================")

    total_size = 0

    for item in summary:

        print(
            f"{item['table']:<15} "
            f"{item['file_size']:>12,} bytes "
            f"{item['status']}"
        )

        total_size += item["file_size"]

    print("--------------------------------------")

    print(f"TOTAL FILE SIZE: {total_size:,} bytes")

    print(f"TOTAL FILES: {len(summary)}")

    print("\nALL FILES UPLOADED AND VERIFIED SUCCESSFULLY")


# =========================================================
# 6. MAIN
# =========================================================

def main():

    parser = argparse.ArgumentParser(
        description="Upload processed Parquet files to S3."
    )

    parser.add_argument(
        "--run-id",
        required=True,
        help="Transformation run ID."
    )

    args = parser.parse_args()

    run_load(args.run_id)


if __name__ == "__main__":

    try:

        main()

    except Exception as error:

        print(f"\nLOAD PIPELINE FAILED: {error}")

        sys.exit(1)
