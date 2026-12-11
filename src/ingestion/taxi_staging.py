import csv
from io import StringIO
from pathlib import Path
import pandas as pd
import pyarrow.parquet as pq
from psycopg2.extensions import connection as PostgresConnection

from src.utils.database import connect_database


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILES = {
    2024: PROJECT_ROOT / "notebooks" / "yellow_tripdata_2024-01.parquet",
    2025: PROJECT_ROOT / "notebooks" / "yellow_tripdata_2025-01.parquet",
}
BATCH_SIZE = 100_000

STAGING_COLUMNS = [
    "source_year",
    "source_row_number",
    "vendor_id",
    "pickup_datetime",
    "dropoff_datetime",
    "passenger_count",
    "trip_distance",
    "ratecode_id",
    "store_and_fwd_flag",
    "pickup_location_id",
    "dropoff_location_id",
    "payment_type",
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "airport_fee",
    "cbd_congestion_fee",
    "trip_duration_min",
]

SOURCE_MAPPING = {
    "VendorID": "vendor_id",
    "tpep_pickup_datetime": "pickup_datetime",
    "tpep_dropoff_datetime": "dropoff_datetime",
    "passenger_count": "passenger_count",
    "trip_distance": "trip_distance",
    "RatecodeID": "ratecode_id",
    "store_and_fwd_flag": "store_and_fwd_flag",
    "PULocationID": "pickup_location_id",
    "DOLocationID": "dropoff_location_id",
    "payment_type": "payment_type",
    "fare_amount": "fare_amount",
    "extra": "extra",
    "mta_tax": "mta_tax",
    "tip_amount": "tip_amount",
    "tolls_amount": "tolls_amount",
    "improvement_surcharge": "improvement_surcharge",
    "total_amount": "total_amount",
    "congestion_surcharge": "congestion_surcharge",
    "Airport_fee": "airport_fee",
    "cbd_congestion_fee": "cbd_congestion_fee",
}


def prepare_batch(df: pd.DataFrame, year: int, start_row: int = 0) -> pd.DataFrame:
    batch = df.copy()
    batch["source_year"] = year
    batch["source_row_number"] = range(start_row, start_row + len(batch))

    for column in SOURCE_MAPPING:
        if column not in batch.columns:
            batch[column] = pd.NA

    batch["trip_duration_min"] = (
        batch["tpep_dropoff_datetime"] - batch["tpep_pickup_datetime"]
    ).dt.total_seconds() / 60

    return batch.rename(columns=SOURCE_MAPPING)


def copy_batch_to_staging(
    batch: pd.DataFrame, connection: PostgresConnection
) -> int:
    buffer = StringIO()
    try:
        export_batch = batch[STAGING_COLUMNS].astype(object)
        export_batch = export_batch.where(pd.notna(export_batch), None)
        export_batch.to_csv(
            buffer,
            index=False,
            header=False,
            na_rep="\\N",
            quoting=csv.QUOTE_MINIMAL,
        )
        buffer.seek(0)

        columns_sql = ", ".join(STAGING_COLUMNS)
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    CREATE TEMP TABLE taxi_batch_temp
                    (LIKE urbix.stg_taxi_trips)
                    ON COMMIT DROP;
                    """
                )
                cursor.copy_expert(
                    f"""
                    COPY taxi_batch_temp ({columns_sql})
                    FROM STDIN
                    WITH (FORMAT CSV, NULL '\\N');
                    """,
                    buffer,
                )
                cursor.execute(
                    f"""
                    INSERT INTO urbix.stg_taxi_trips ({columns_sql})
                    SELECT {columns_sql}
                    FROM taxi_batch_temp
                    ON CONFLICT (source_year, source_row_number)
                    DO NOTHING;
                    """
                )
                return cursor.rowcount
    finally:
        buffer.close()


def ingest_year_to_staging(
    year: int,
    max_batches: int | None = None,
    *,
    batch_size: int = BATCH_SIZE,
) -> dict[str, int]:
    if year not in DATA_FILES:
        raise ValueError(f"Unsupported taxi dataset year: {year}")
    if batch_size < 1:
        raise ValueError("batch_size must be at least one.")
    if max_batches is not None and max_batches < 1:
        raise ValueError("max_batches must be at least one when provided.")

    file_path = DATA_FILES[year]
    if not file_path.exists():
        raise FileNotFoundError(file_path)

    parquet_file = pq.ParquetFile(file_path)
    total_rows = parquet_file.metadata.num_rows
    processed_rows = 0
    inserted_rows = 0
    batch_number = 0
    connection = connect_database()

    try:
        for arrow_batch in parquet_file.iter_batches(batch_size=batch_size):
            df = arrow_batch.to_pandas()
            prepared = prepare_batch(df, year=year, start_row=processed_rows)
            inserted_rows += copy_batch_to_staging(prepared, connection)
            processed_rows += len(df)
            batch_number += 1

            print(
                f"Year: {year} | "
                f"Batch: {batch_number} | "
                f"Processed: {processed_rows:,}/{total_rows:,} | "
                f"Inserted: {inserted_rows:,}"
            )

            if max_batches is not None and batch_number >= max_batches:
                break
    finally:
        connection.close()

    return {
        "year": year,
        "processed": processed_rows,
        "inserted": inserted_rows,
    }
