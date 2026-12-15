import psycopg2
from psycopg2 import sql

from utils.config import SQL_STATEMENT_TIMEOUT_MS
from utils.logger import get_logger

logger = get_logger(__name__)


class DatabaseUtil:

    def __init__(self, db_config):
        self.db_config = db_config

        try:
            self.connection = psycopg2.connect(**db_config)

        except Exception as e:
            logger.error(f"Error connecting to the database: {e}")
            self.connection = None

    def schema_details(self, schema_name):

        connection = self.connection
        if connection is None:
            return "Error fetching schema details: no database connection."

        cursor = None
        schema_info_context = f"Database Schema: {schema_name}\n"

        try:
            cursor = connection.cursor()

            cursor.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = %s ORDER BY table_name;",
                (schema_name,),
            )
            tables_list = cursor.fetchall()

            for table in tables_list:
                table_name = table[0]
                schema_info_context = f"{schema_info_context}\nTable: {table_name}\n"

                # Adding Columns & Data Types
                cursor.execute(
                    "SELECT column_name, data_type FROM information_schema.columns "
                    "WHERE table_schema = %s AND table_name = %s "
                    "ORDER BY ordinal_position;",
                    (schema_name, table_name),
                )
                columns_list = cursor.fetchall()

                for column in columns_list:
                    column_name = column[0]
                    data_type = column[1]
                    schema_info_context = f"{schema_info_context}  Column: {column_name}, Data Type: {data_type}\n"

                # Adding Sample Data (identifiers safely quoted)
                cursor.execute(
                    sql.SQL("SELECT * FROM {}.{} LIMIT 5;").format(
                        sql.Identifier(schema_name), sql.Identifier(table_name)
                    )
                )
                sample_data = cursor.fetchall()
                schema_info_context = f"{schema_info_context}  Sample Data:\n"
                for row in sample_data:
                    schema_info_context = f"{schema_info_context}    {row}\n"

        except Exception as e:
            logger.error(f"Error fetching schema details: {e}")
            schema_info_context = f"Error fetching schema details: {e}"

        finally:
            if cursor:
                cursor.close()
            connection.close()

        return schema_info_context

    def execute_sql(self, query):
        """
        Executes a query inside a READ ONLY transaction with a statement timeout,
        so even if an unsafe query slipped past the guardrails, the database
        would refuse to change any data.
        """
        connection = self.connection
        if connection is None:
            return "Error executing query: no database connection."

        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute("SET TRANSACTION READ ONLY;")
            cursor.execute(
                "SET LOCAL statement_timeout = %s;", (SQL_STATEMENT_TIMEOUT_MS,)
            )
            cursor.execute(query)
            result = cursor.fetchall()
            return str(result)
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return f"Error executing query: {e}"
        finally:
            # Nothing should ever be written, so always roll back
            connection.rollback()
            if cursor:
                cursor.close()
            connection.close()


if __name__ == "__main__":
    # Manual check: prints the schema context the SQL agent sends to the LLM
    from utils.config import DB_SCHEMA, get_db_config

    obj = DatabaseUtil(get_db_config())
    print(obj.schema_details(DB_SCHEMA))
