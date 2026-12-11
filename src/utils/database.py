import os
import socket
from pathlib import Path
from urllib.parse import urlparse

import psycopg2
from dotenv import load_dotenv
from psycopg2.extensions import connection as PostgresConnection

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILES = (PROJECT_ROOT / ".env", PROJECT_ROOT / ".env.local")

for env_file in ENV_FILES:
    load_dotenv(env_file, override=False)


def get_database_url() -> str:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is missing. Set it in the project .env/.env.local "
            "file or in the process environment."
        )
    return database_url


def get_database_host(database_url: str | None = None) -> str:
    parsed_url = urlparse(database_url or get_database_url())
    if parsed_url.scheme not in {"postgres", "postgresql"}:
        raise ValueError("DATABASE_URL must use the PostgreSQL URL scheme.")
    if not parsed_url.hostname:
        raise ValueError("DATABASE_URL must contain a PostgreSQL hostname.")
    return parsed_url.hostname


def resolve_database_host(
    hostname: str | None = None,
    *,
    family: socket.AddressFamily = socket.AF_UNSPEC,
) -> tuple[str, ...]:
    host = hostname or get_database_host()
    parsed_url = urlparse(get_database_url())
    port = parsed_url.port or 5432
    records = socket.getaddrinfo(
        host,
        port,
        family=family,
        type=socket.SOCK_STREAM,
    )
    return tuple(sorted({str(record[4][0]) for record in records}))


def connect_database(*, connect_timeout: int = 15) -> PostgresConnection:
    if connect_timeout < 1:
        raise ValueError("connect_timeout must be at least one second.")

    database_url = get_database_url()
    host = get_database_host(database_url)
    parsed_url = urlparse(database_url)
    port = parsed_url.port or 5432

    try:
        resolve_database_host(host)
    except socket.gaierror as exc:
        raise ConnectionError(
            f"DNS resolution failed for Neon host {host!r} "
            f"(Windows socket error {exc.errno}). Check the configured DNS resolver."
        ) from exc

    try:
        return psycopg2.connect(
            dsn=database_url,
            connect_timeout=connect_timeout,
            sslmode="require",
        )
    except psycopg2.OperationalError as exc:
        sqlstate = exc.pgcode or "unavailable"
        raise ConnectionError(
            f"Neon PostgreSQL connection to {host}:{port} failed "
            f"(SQLSTATE {sqlstate}). Check network access, SSL, and database credentials."
        ) from exc


def main() -> None:
    connection = connect_database()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT current_database(), version(),
                       (SELECT ssl FROM pg_stat_ssl
                        WHERE pid = pg_backend_pid())
                """
            )
            result = cursor.fetchone()
        if result is None:
            raise RuntimeError("The Neon connection check returned no result.")
        database, version, ssl_enabled = result
        print(f"Connected to Neon database: {database}")
        print(version)
        print(f"SSL active: {ssl_enabled}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
