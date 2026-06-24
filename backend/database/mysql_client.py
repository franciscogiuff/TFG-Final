import os
import mysql.connector.pooling

mysql_pool = mysql.connector.pooling.MySQLConnectionPool(
    pool_name="poc_pool",
    pool_size=5,
    host=os.getenv("MYSQL_HOST", "localhost"),
    port=int(os.getenv("MYSQL_PORT", 3306)),
    database=os.getenv("MYSQL_DATABASE", "compliance_db"),
    user=os.getenv("MYSQL_USER", "compliance_user"),
    password=os.getenv("MYSQL_PASSWORD", "compliance123"),
)


def close_pool() -> None:
    """Libera conexiones del pool al apagar la app (la API pública varía según versión)."""
    try:
        if hasattr(mysql_pool, "close"):
            mysql_pool.close()
        elif hasattr(mysql_pool, "_remove_connections"):
            mysql_pool._remove_connections()
    except Exception:
        pass


def run_mysql(sql: str, params: tuple) -> tuple[list[dict], float]:
    """Returns (rows, elapsed_ms). Time covers only query execution."""
    import time

    conn = mysql_pool.get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        start = time.perf_counter()
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        elapsed_ms = (time.perf_counter() - start) * 1000
    finally:
        cursor.close()
        conn.close()

    return rows, round(elapsed_ms, 3)
