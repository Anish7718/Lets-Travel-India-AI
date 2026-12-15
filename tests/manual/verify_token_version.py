from sqlalchemy import text
from backend.app.db.session import engine

try:
    with engine.connect() as conn:
        column = conn.execute(
            text("""
                SELECT column_name, data_type, column_default, is_nullable
                FROM information_schema.columns
                WHERE table_name = 'users'
                AND column_name = 'token_version'
            """)
        ).fetchone()

        users = conn.execute(
            text("SELECT id, token_version FROM users")
        ).fetchall()

        print("Token Version Column:", column)
        print("Existing Users:", users)

except Exception as error:
    print("Verification failed:", error)