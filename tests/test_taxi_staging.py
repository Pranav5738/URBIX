import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd

from src.ingestion import taxi_staging


class FakeArrowBatch:
    def __init__(self, frame: pd.DataFrame) -> None:
        self.frame = frame

    def to_pandas(self) -> pd.DataFrame:
        return self.frame


class FakeParquetFile:
    def __init__(self, batches: list[FakeArrowBatch]) -> None:
        self.batches = batches
        self.metadata = SimpleNamespace(
            num_rows=sum(len(batch.frame) for batch in batches)
        )
        self.requested_batch_size: int | None = None

    def iter_batches(self, batch_size: int) -> list[FakeArrowBatch]:
        self.requested_batch_size = batch_size
        return self.batches


class FakeConnection:
    def __init__(self) -> None:
        self.closed = False

    def close(self) -> None:
        self.closed = True


def make_batch(size: int, minute_offset: int) -> FakeArrowBatch:
    pickup = pd.date_range(
        "2024-01-01",
        periods=size,
        freq="min",
    ) + pd.Timedelta(minutes=minute_offset)
    frame = pd.DataFrame(
        {
            "tpep_pickup_datetime": pickup,
            "tpep_dropoff_datetime": pickup + pd.Timedelta(minutes=5),
            "VendorID": range(1, size + 1),
        }
    )
    return FakeArrowBatch(frame)


class TaxiStagingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.file_path = Path(self.temp_dir.name) / "taxi.parquet"
        self.file_path.touch()
        self.connection = FakeConnection()
        self.parquet_file = FakeParquetFile(
            [make_batch(2, 0), make_batch(1, 2)]
        )

    def test_ingestion_without_batch_limit_processes_all_batches(self) -> None:
        prepared_batches: list[pd.DataFrame] = []

        def capture_insert(batch: pd.DataFrame, connection: FakeConnection) -> int:
            self.assertIs(connection, self.connection)
            prepared_batches.append(batch)
            return len(batch)

        with (
            patch.object(
                taxi_staging,
                "DATA_FILES",
                {2024: self.file_path},
            ),
            patch.object(
                taxi_staging.pq,
                "ParquetFile",
                return_value=self.parquet_file,
            ),
            patch.object(
                taxi_staging,
                "connect_database",
                return_value=self.connection,
            ),
            patch.object(
                taxi_staging,
                "copy_batch_to_staging",
                side_effect=capture_insert,
            ),
        ):
            result = taxi_staging.ingest_year_to_staging(2024)

        self.assertEqual(
            result,
            {"year": 2024, "processed": 3, "inserted": 3},
        )
        self.assertEqual(self.parquet_file.requested_batch_size, 100_000)
        self.assertEqual(
            [batch["source_row_number"].tolist() for batch in prepared_batches],
            [[0, 1], [2]],
        )
        self.assertTrue(self.connection.closed)

    def test_batch_limit_stops_after_requested_batch(self) -> None:
        with (
            patch.object(
                taxi_staging,
                "DATA_FILES",
                {2024: self.file_path},
            ),
            patch.object(
                taxi_staging.pq,
                "ParquetFile",
                return_value=self.parquet_file,
            ),
            patch.object(
                taxi_staging,
                "connect_database",
                return_value=self.connection,
            ),
            patch.object(
                taxi_staging,
                "copy_batch_to_staging",
                return_value=2,
            ) as copy_batch,
        ):
            result = taxi_staging.ingest_year_to_staging(
                2024,
                max_batches=1,
                batch_size=10,
            )

        self.assertEqual(
            result,
            {"year": 2024, "processed": 2, "inserted": 2},
        )
        self.assertEqual(copy_batch.call_count, 1)
        self.assertEqual(self.parquet_file.requested_batch_size, 10)
        self.assertTrue(self.connection.closed)


if __name__ == "__main__":
    unittest.main()
