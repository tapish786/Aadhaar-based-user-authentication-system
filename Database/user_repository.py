from Database.db_connection import get_connection

def find_user(user_id):
    conn = get_connection()
    if not conn:
        return None

    cursor = conn.cursor()

    cursor.execute(
        "SELECT NAME, STATUS FROM AADHAAR_USERS WHERE USER_ID = :id",
        {"id": user_id}
    )

    row = cursor.fetchone()

    cursor.close()
    conn.close()

    return row