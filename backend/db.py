from functools import lru_cache

import snowflake.connector
from fastapi import HTTPException
from snowflake.connector import DictCursor
from snowflake.connector.errors import DatabaseError, ProgrammingError

from backend.config import MARTS_SCHEMA, SNOWFLAKE

# Our routers use ? for parameters, the connector uses %s by default
snowflake.connector.paramstyle = "qmark"


@lru_cache
def get_connection() -> snowflake.connector.SnowflakeConnection:
    """One shared connection, created on first use."""
    return snowflake.connector.connect(**SNOWFLAKE)


def query(sql: str, params: list | None = None) -> list[dict]:
    """Run a query against Snowflake and return rows as dicts with lowercase keys."""
    try:
        connection = get_connection()
        if connection.is_closed():
            get_connection.cache_clear()
            connection = get_connection()

        with connection.cursor(DictCursor) as cursor:
            cursor.execute(sql, params or [])
            rows = cursor.fetchall()
    except ProgrammingError as e:
        # 2003 = object does not exist (mart or schema not built)
        status = 503 if e.errno == 2003 else 500
        raise HTTPException(status_code=status, detail=f"Snowflake query failed: {e.msg}") from e
    except DatabaseError as e:
        get_connection.cache_clear()
        raise HTTPException(status_code=503, detail=f"Could not connect to Snowflake: {e.msg}") from e

    # Snowflake returns column names in UPPERCASE, Pydantic models use lowercase
    return [{key.lower(): value for key, value in row.items()} for row in rows]


def mart(name: str) -> str:
    """Return the fully qualified name of a mart table."""
    return f"{MARTS_SCHEMA}.{name}"
