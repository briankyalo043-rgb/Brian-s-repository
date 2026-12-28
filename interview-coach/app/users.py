"""Add an account or reset a password:  python -m app.users NAME"""
import getpass
import sys

from . import store

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m app.users NAME")
    try:
        store.add_user(sys.argv[1], getpass.getpass("Password (10+ characters): "))
    except ValueError as e:
        sys.exit(str(e))
    print("Saved.")
