#!/usr/bin/env python3
import os
import socket
import time


def wait_for_db():
    if os.getenv("DB_ENGINE", "sqlite").lower() == "sqlite":
        print("Using SQLite; no database service to wait for.")
        return
    host = os.getenv("DB_HOST", "mysql")
    port = int(os.getenv("DB_PORT", "3306"))
    timeout = float(os.getenv("DB_WAIT_TIMEOUT", "45"))
    sleep = float(os.getenv("DB_WAIT_INTERVAL", "1"))

    deadline = time.time() + timeout
    attempt = 0
    while True:
        attempt += 1
        try:
            with socket.create_connection((host, port), timeout=2):
                print(f"Database {host}:{port} is available (attempt {attempt}).")
                return
        except OSError as e:
            if time.time() >= deadline:
                raise SystemExit(f"Timed out waiting for DB {host}:{port}: {e}")
            print(f"Waiting for DB {host}:{port} (attempt {attempt})...")
            time.sleep(sleep)


if __name__ == "__main__":
    wait_for_db()
