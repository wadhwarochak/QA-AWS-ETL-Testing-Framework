
import os
import time

import boto3
from dotenv import load_dotenv


PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))


class AthenaClient:

    def __init__(self):

        self.region = os.getenv("AWS_REGION", "ap-south-1")
        self.database = "rw-qa_etl_testing_db"
        self.workgroup = "primary"

        self.output_location = os.getenv("ATHENA_OUTPUT_LOCATION")

        if not self.output_location:
            raise ValueError("ATHENA_OUTPUT_LOCATION is missing in .env")

        self.client = boto3.client(
            "athena",
            region_name=self.region
        )

    def execute_query(self, query):

        response = self.client.start_query_execution(
            QueryString=query,
            QueryExecutionContext={
                "Database": self.database,
                "Catalog": "AwsDataCatalog"
            },
            ResultConfiguration={
                "OutputLocation": self.output_location
            },
            WorkGroup=self.workgroup
        )

        query_execution_id = response["QueryExecutionId"]

        print(f"Athena Query ID: {query_execution_id}")

        while True:

            result = self.client.get_query_execution(
                QueryExecutionId=query_execution_id
            )

            status = result["QueryExecution"]["Status"]["State"]

            if status == "SUCCEEDED":
                print("Athena query completed successfully.")
                break

            if status in ("FAILED", "CANCELLED"):
                reason = result["QueryExecution"]["Status"].get(
                    "StateChangeReason",
                    "Unknown error"
                )
                raise RuntimeError(
                    f"Athena query {status}: {reason}"
                )

            time.sleep(2)

        return query_execution_id

    def get_query_results(self, query_execution_id):

        results = []
        next_token = None
        column_names = None

        while True:

            params = {
                "QueryExecutionId": query_execution_id
            }

            if next_token:
                params["NextToken"] = next_token

            response = self.client.get_query_results(**params)

            rows = response["ResultSet"]["Rows"]

            for row in rows:

                values = [
                    cell.get("VarCharValue")
                    for cell in row["Data"]
                ]

                if column_names is None:
                    column_names = values
                    continue

                results.append(dict(zip(column_names, values)))

            next_token = response.get("NextToken")

            if not next_token:
                break

        return results

    def execute_and_fetch(self, query):

        query_id = self.execute_query(query)

        return self.get_query_results(query_id)
