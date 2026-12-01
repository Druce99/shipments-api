import os
import sys
import time
from contextlib import closing

import psycopg2


def main() -> int:
    host = os.getenv("DB_HOST", "postgres")
    for attempt in range(1, 11):
        try:
            with closing(psycopg2.connect(
                host=host,
                port=os.getenv("DB_PORT", "5432"),
                dbname=os.environ["DB_NAME"],
                user=os.environ["DB_USER"],
                password=os.environ["DB_PASSWORD"],
                connect_timeout=3,
            )) as connection, connection.cursor() as cursor:
                cursor.execute("""
                    SELECT current_database(), count(*)
                    FROM information_schema.tables
                    WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
                """)
                database, tables = cursor.fetchone()
                print(f"OK: database={database}; tables={tables}", flush=True)
                return 0
        except psycopg2.OperationalError as error:
            reason = str(error).splitlines()[0]
            print(f"Attempt {attempt}/10: {reason}", file=sys.stderr, flush=True)
            if attempt < 10:
                time.sleep(3)
    return 1


if __name__ == "__main__":
    sys.exit(main())
