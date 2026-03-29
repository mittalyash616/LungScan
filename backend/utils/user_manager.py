import os
import csv
import threading
from typing import Optional, Dict

_USER_DB_PATH = "users.csv"
_USER_COLUMNS = ["email", "hashed_password", "full_name"]
_user_lock = threading.Lock()

def _ensure_user_file_exists():
    """Create the users CSV if it doesn't already exist."""
    if not os.path.isfile(_USER_DB_PATH):
        with open(_USER_DB_PATH, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=_USER_COLUMNS)
            writer.writeheader()

def get_user_by_email(email: str) -> Optional[Dict[str, str]]:
    """Retrieve a user record from the CSV by email."""
    _ensure_user_file_exists()
    with _user_lock:
        try:
            with open(_USER_DB_PATH, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row["email"].lower() == email.lower():
                        return row
        except Exception as e:
            print(f"Error reading user DB: {e}")
    return None

def create_user(email: str, hashed_password: str, full_name: str) -> bool:
    """Register a new user in the CSV database."""
    _ensure_user_file_exists()
    
    # Check for duplicates first
    if get_user_by_email(email):
        return False
    
    with _user_lock:
        try:
            with open(_USER_DB_PATH, mode="a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=_USER_COLUMNS)
                writer.writerow({
                    "email": email.lower(),
                    "hashed_password": hashed_password,
                    "full_name": full_name
                })
            return True
        except Exception as e:
            print(f"Error writing to user DB: {e}")
            return False
