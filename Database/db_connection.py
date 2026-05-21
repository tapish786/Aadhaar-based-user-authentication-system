import oracledb

# Initialize Oracle Client (important for Oracle 10g)
oracledb.init_oracle_client(lib_dir=r"C:\oraclexe\instantclient")

def get_connection():
    try:
        conn = oracledb.connect(
            user="tapish",
            password="tapish123",
            dsn="localhost/XE"
        )
        return conn
    except Exception as e:
        print("Database connection error:", e)
        return None