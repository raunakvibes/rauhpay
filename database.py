import hashlib
import os
import sqlite3
import uuid
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rauhpay.db")
STARTING_BALANCE = 25000.00


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_pin(pin: str, salt: str | None = None) -> str:
    if salt is None:
        salt = os.urandom(16).hex()
    digest = hashlib.sha256(f"{salt}:{pin}".encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def verify_pin(pin: str, stored_hash: str) -> bool:
    try:
        salt, expected_digest = stored_hash.split("$", 1)
    except ValueError:
        return False
    check_digest = hashlib.sha256(f"{salt}:{pin}".encode("utf-8")).hexdigest()
    return check_digest == expected_digest


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            wallet_id TEXT UNIQUE NOT NULL,
            pin_hash TEXT NOT NULL,
            balance REAL NOT NULL DEFAULT 25000.00,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            txn_ref TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            title TEXT NOT NULL,
            counterparty TEXT NOT NULL,
            amount REAL NOT NULL,
            direction TEXT NOT NULL,
            status TEXT NOT NULL,
            note TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # Seed default demo account if empty
    cur.execute("SELECT COUNT(*) AS cnt FROM users")
    if cur.fetchone()["cnt"] == 0:
        demo_pin_hash = hash_pin("1234")
        created = now_str()
        cur.execute(
            """
            INSERT INTO users (full_name, phone, wallet_id, pin_hash, balance, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("Raunak Demo User", "9800000000", "RHP-98000000", demo_pin_hash, STARTING_BALANCE, created),
        )
        user_id = cur.lastrowid

        seed_txns = [
            (
                f"RHP-{uuid.uuid4().hex[:8].upper()}",
                user_id,
                "Welcome Demo",
                "Demo Opening Balance (NPR)",
                "RAUHPAY Demo Vault",
                25000.00,
                "CREDIT",
                "DEMO COMPLETED",
                "Simulated starting balance. No real money.",
                created,
            ),
            (
                f"RHP-{uuid.uuid4().hex[:8].upper()}",
                user_id,
                "Mobile Recharge",
                "Demo NTC Top-Up",
                "9841000000 (Nepal Telecom)",
                100.00,
                "DEBIT",
                "DEMO COMPLETED",
                "Simulated mobile recharge for testing.",
                created,
            ),
        ]
        # Adjust starting balance after sample seed debit so net is Rs. 25,000.00
        cur.execute("UPDATE users SET balance = ? WHERE id = ?", (STARTING_BALANCE, user_id))
        for txn in seed_txns:
            cur.execute(
                """
                INSERT INTO transactions
                (txn_ref, user_id, category, title, counterparty, amount, direction, status, note, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                txn,
            )

        cur.execute(
            """
            INSERT INTO notifications (user_id, title, message, is_read, created_at)
            VALUES (?, ?, ?, 0, ?)
            """,
            (
                user_id,
                "Welcome to RAUHPAY (Demo)",
                "Your demo wallet has Rs. 25,000.00 NPR. Default demo PIN is 1234. All transactions are simulated.",
                created,
            ),
        )

    conn.commit()
    conn.close()


def register_user(full_name: str, phone: str, pin: str) -> tuple[bool, str]:
    full_name = full_name.strip()
    phone = phone.strip()
    pin = pin.strip()

    if len(full_name) < 2:
        return False, "Please enter your full name."
    if not phone.isdigit() or len(phone) < 7:
        return False, "Please enter a valid phone number (digits only)."
    if not pin.isdigit() or len(pin) != 4:
        return False, "PIN must be exactly 4 digits."

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE phone = ?", (phone,))
    if cur.fetchone():
        conn.close()
        return False, "This phone number is already registered in RAUHPAY."

    wallet_id = f"RHP-{phone[-6:]}-{uuid.uuid4().hex[:3].upper()}"
    created = now_str()
    pin_hash = hash_pin(pin)

    cur.execute(
        """
        INSERT INTO users (full_name, phone, wallet_id, pin_hash, balance, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (full_name, phone, wallet_id, pin_hash, STARTING_BALANCE, created),
    )
    user_id = cur.lastrowid

    txn_ref = f"RHP-{uuid.uuid4().hex[:8].upper()}"
    cur.execute(
        """
        INSERT INTO transactions
        (txn_ref, user_id, category, title, counterparty, amount, direction, status, note, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            txn_ref,
            user_id,
            "Demo Credit",
            "Initial Demo Wallet Credit",
            "RAUHPAY Demo System",
            STARTING_BALANCE,
            "CREDIT",
            "DEMO COMPLETED",
            "Simulated starting balance of Rs. 25,000.00.",
            created,
        ),
    )

    cur.execute(
        """
        INSERT INTO notifications (user_id, title, message, is_read, created_at)
        VALUES (?, ?, ?, 0, ?)
        """,
        (
            user_id,
            "Account Created (Demo)",
            f"Welcome {full_name}! Demo balance Rs. 25,000.00 added. Never share your PIN.",
            created,
        ),
    )

    conn.commit()
    conn.close()
    return True, f"Account ready! Wallet ID: {wallet_id} (Demo Balance: Rs. 25,000.00)"


def authenticate_user(phone: str, pin: str) -> tuple[bool, str, dict | None]:
    phone = phone.strip()
    pin = pin.strip()
    if not phone or not pin:
        return False, "Enter both phone number and 4-digit PIN.", None

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE phone = ?", (phone,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return False, "No account found for this phone number. Register first.", None
    if not verify_pin(pin, row["pin_hash"]):
        return False, "Incorrect 4-digit PIN.", None

    return True, "Login successful.", dict(row)


def get_user_by_id(user_id: int) -> dict | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def _record_notification(cur, user_id: int, title: str, message: str, created_at: str):
    cur.execute(
        """
        INSERT INTO notifications (user_id, title, message, is_read, created_at)
        VALUES (?, ?, ?, 0, ?)
        """,
        (user_id, title, message, created_at),
    )


def perform_transaction(
    user_id: int,
    category: str,
    title: str,
    counterparty: str,
    amount: float,
    direction: str,
    note: str = "",
) -> tuple[bool, str, dict | None]:
    if amount <= 0:
        return False, "Amount must be greater than Rs. 0.00.", None
    if amount > 1000000:
        return False, "Demo single transaction limit is Rs. 1,000,000.00.", None

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cur.fetchone()
    if not user:
        conn.close()
        return False, "User not found.", None

    current_bal = float(user["balance"])
    if direction == "DEBIT" and current_bal < amount:
        conn.close()
        return False, f"Insufficient demo balance. Available: Rs. {current_bal:,.2f}", None

    new_bal = current_bal + amount if direction == "CREDIT" else current_bal - amount
    created = now_str()
    txn_ref = f"RHP-{uuid.uuid4().hex[:8].upper()}"
    final_note = note.strip() if note.strip() else "Simulated RAUHPAY demo transaction (no real funds)."

    cur.execute("UPDATE users SET balance = ? WHERE id = ?", (round(new_bal, 2), user_id))
    cur.execute(
        """
        INSERT INTO transactions
        (txn_ref, user_id, category, title, counterparty, amount, direction, status, note, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            txn_ref,
            user_id,
            category,
            title,
            counterparty,
            round(amount, 2),
            direction,
            "DEMO COMPLETED",
            final_note,
            created,
        ),
    )

    sign = "+" if direction == "CREDIT" else "-"
    _record_notification(
        cur,
        user_id,
        f"{category} ({sign}Rs. {amount:,.2f})",
        f"{title} — {counterparty}. New demo balance: Rs. {new_bal:,.2f}",
        created,
    )

    conn.commit()
    cur.execute("SELECT * FROM transactions WHERE txn_ref = ?", (txn_ref,))
    txn_row = dict(cur.fetchone())
    conn.close()

    return True, f"Demo transaction completed ({sign}Rs. {amount:,.2f}).", txn_row


def get_transactions(user_id: int) -> list[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM transactions WHERE user_id = ? ORDER BY id DESC",
        (user_id,),
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_notifications(user_id: int) -> list[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC",
        (user_id,),
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def mark_all_notifications_read(user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()


def change_pin(user_id: int, old_pin: str, new_pin: str) -> tuple[bool, str]:
    old_pin = old_pin.strip()
    new_pin = new_pin.strip()
    if not new_pin.isdigit() or len(new_pin) != 4:
        return False, "New PIN must be exactly 4 digits."
    if old_pin == new_pin:
        return False, "New PIN must be different from the current PIN."

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT pin_hash FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    if not row or not verify_pin(old_pin, row["pin_hash"]):
        conn.close()
        return False, "Current PIN is incorrect."

    new_hash = hash_pin(new_pin)
    created = now_str()
    cur.execute("UPDATE users SET pin_hash = ? WHERE id = ?", (new_hash, user_id))
    _record_notification(
        cur,
        user_id,
        "Demo PIN Updated",
        "Your RAUHPAY 4-digit wallet PIN was updated locally.",
        created,
    )
    conn.commit()
    conn.close()
    return True, "4-digit PIN updated successfully."
