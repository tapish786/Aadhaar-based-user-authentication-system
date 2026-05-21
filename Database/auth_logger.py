from Database.db_connection import get_connection

def log_attempt(user_id, result):
    conn = get_connection()
    if not conn:
        return

    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO AUTH_LOG (USER_ID, RESULT) VALUES (:id, :res)",
        {"id": user_id, "res": result}
    )

    conn.commit()

    cursor.close()
    conn.close()