"""
Intentional anti-pattern demo: one class doing everything for the Clean Code Bot.

Feed this file to clean_code_bot.py to exercise refactoring away from a god class.
"""

from __future__ import annotations

import csv
import json
import sqlite3
import tempfile
from pathlib import Path
from typing import Any


class InventoryManager:
    """Does inventory, orders, shipping labels, email text, backups, and CLI-ish printing."""

    def __init__(self, db_path: str, backup_dir: str) -> None:
        self.db_path = db_path
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_path)
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS items (sku TEXT PRIMARY KEY, qty INTEGER, price REAL)"
        )
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, sku TEXT, qty INTEGER)"
        )
        self._conn.commit()
        self._last_email_draft = ""

    def add_item(self, sku: str, qty: int, price: float) -> None:
        self._conn.execute(
            "INSERT OR REPLACE INTO items (sku, qty, price) VALUES (?, ?, ?)",
            (sku, qty, price),
        )
        self._conn.commit()

    def place_order(self, sku: str, qty: int) -> int:
        cur = self._conn.execute("SELECT MAX(id) FROM orders")
        row = cur.fetchone()
        next_id = (row[0] or 0) + 1
        self._conn.execute(
            "INSERT INTO orders (id, sku, qty) VALUES (?, ?, ?)", (next_id, sku, qty)
        )
        self._conn.commit()
        return next_id

    def ship_order(self, order_id: int, carrier: str) -> str:
        cur = self._conn.execute(
            "SELECT sku, qty FROM orders WHERE id = ?", (order_id,)
        )
        row = cur.fetchone()
        if not row:
            return "ERR"
        sku, qty = row
        label = f"{carrier}|{order_id}|{sku}|x{qty}"
        self._last_email_draft = (
            f"Subject: Shipped\n\nOrder {order_id} for {qty} of {sku} via {carrier}."
        )
        return label

    def send_email_preview(self) -> str:
        return self._last_email_draft

    def export_csv(self, out_path: str) -> None:
        rows = self._conn.execute("SELECT sku, qty, price FROM items").fetchall()
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["sku", "qty", "price"])
            w.writerows(rows)

    def backup_json_snapshot(self) -> str:
        items = self._conn.execute("SELECT sku, qty, price FROM items").fetchall()
        orders = self._conn.execute("SELECT id, sku, qty FROM orders").fetchall()
        payload: dict[str, Any] = {"items": items, "orders": orders}
        path = self.backup_dir / "snapshot.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return str(path)

    def print_dashboard(self) -> None:
        print("=== DASHBOARD ===")
        for row in self._conn.execute("SELECT sku, qty, price FROM items"):
            print("ITEM", row)
        for row in self._conn.execute("SELECT id, sku, qty FROM orders"):
            print("ORDER", row)
        print("EMAIL:", self._last_email_draft)

    def close(self) -> None:
        self._conn.close()


if __name__ == "__main__":
    tmp = Path(tempfile.mkdtemp(prefix="clean_code_bot_god_"))
    inv = InventoryManager(":memory:", backup_dir=str(tmp))
    inv.add_item("ABC", 10, 9.99)
    oid = inv.place_order("ABC", 2)
    inv.ship_order(oid, "UPS")
    inv.print_dashboard()
    inv.close()
