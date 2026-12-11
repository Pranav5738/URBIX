import socket
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.database import (
    ENV_FILES,
    connect_database,
    get_database_host,
    get_database_url,
)


class NeonConnectionDiagnostic(unittest.TestCase):
    def test_neon_connection(self) -> None:
        print(f"\n[1/6] Python interpreter: {sys.executable}", flush=True)
        expected = PROJECT_ROOT / ".venv-1" / "Scripts" / "python.exe"
        print(
            f"      Expected project interpreter: {expected} "
            f"({'active' if Path(sys.executable).resolve() == expected.resolve() else 'not active'})",
            flush=True,
        )

        print("[2/6] Loading project environment", flush=True)
        database_url = get_database_url()
        env_files = ", ".join(str(path) for path in ENV_FILES if path.is_file())
        print(f"      Environment files checked: {env_files or 'none'}", flush=True)
        print("      DATABASE_URL: present (value hidden)", flush=True)

        print("[3/6] Parsing database URL", flush=True)
        parsed_url = urlparse(database_url)
        host = get_database_host(database_url)
        database = parsed_url.path.lstrip("/").split("?", 1)[0]
        configured_sslmode = parse_qs(parsed_url.query).get("sslmode", ["not set"])[0]
        self.assertTrue(database, "DATABASE_URL must include a database name.")
        self.assertTrue(parsed_url.username, "DATABASE_URL must include a username.")
        print(f"      Host: {host}", flush=True)
        print(f"      Database: {database}", flush=True)
        print(f"      Username: present (value hidden)", flush=True)
        print(f"      URL sslmode: {configured_sslmode}", flush=True)
        print("      Connection enforces sslmode=require", flush=True)
        self.assertEqual(configured_sslmode, "require")

        print("[4/6] Resolving hostname with Windows socket.getaddrinfo", flush=True)
        resolved_addresses: set[str] = set()
        for family, label in (
            (socket.AF_INET, "IPv4"),
            (socket.AF_INET6, "IPv6"),
        ):
            try:
                records = socket.getaddrinfo(
                    host,
                    parsed_url.port or 5432,
                    family=family,
                    type=socket.SOCK_STREAM,
                )
                addresses = sorted({str(record[4][0]) for record in records})
                resolved_addresses.update(addresses)
                print(f"      {label}: {', '.join(addresses)}", flush=True)
            except socket.gaierror as exc:
                print(
                    f"      {label}: failed (socket error {exc.errno}: {exc.strerror})",
                    flush=True,
                )
        if not resolved_addresses:
            print(f"      [FAIL] DNS resolution for {host}", flush=True)
        self.assertTrue(
            resolved_addresses,
            f"DNS stage failed for {host}; Windows' configured resolver returned no addresses.",
        )

        print("[5/6] Connecting to PostgreSQL over SSL", flush=True)
        try:
            connection = connect_database(connect_timeout=15)
        except ConnectionError as exc:
            print(f"      [FAIL] PostgreSQL connectivity: {exc}", flush=True)
            raise
        print("      [PASS] PostgreSQL connection established", flush=True)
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
                self.fail("PostgreSQL returned no diagnostic row.")
            database_name, server_version, ssl_active = result
            print(f"      PostgreSQL connection: successful ({database_name})", flush=True)
            print(f"      Server: {server_version}", flush=True)
            print(f"      SSL active: {ssl_active}", flush=True)
            print("[6/6] Verifying SSL and closing connection", flush=True)
            self.assertTrue(ssl_active, "The PostgreSQL connection is not using SSL.")
        finally:
            connection.close()
            print("      Connection closed", flush=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
