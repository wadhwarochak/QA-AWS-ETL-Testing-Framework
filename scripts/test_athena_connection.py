
from aws.athena.athena_client import AthenaClient


def main():

    athena = AthenaClient()

    query = """
        SELECT
            'customers' AS table_name,
            COUNT(*) AS total_records
        FROM customers
    """

    results = athena.execute_and_fetch(query)

    print("\nAthena Query Results")
    print("--------------------")

    for row in results:
        print(row)


if __name__ == "__main__":
    main()
