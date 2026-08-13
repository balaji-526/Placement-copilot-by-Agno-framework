import os
from agno.db.sqlite import SqliteDb


_DB_DIR = os.path.dirname(os.path.abspath(__file__))


DB_FILE = os.path.join(_DB_DIR, "placement_copilot.db")


sqlite_storage = SqliteDb(
    db_file=DB_FILE,
)


def get_storage() -> SqliteDb:
    
   return sqlite_storage
