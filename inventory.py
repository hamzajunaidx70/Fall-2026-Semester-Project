"""Command-line store inventory manager backed by SQLite."""

import argparse
import math
import sqlite3
from pathlib import Path
from typing import Callable


DEFAULT_LOW_STOCK_THRESHOLD = 5


class Inventory:
    """Persistence and validation for inventory products."""

    def __init__(self, database_path: str | Path = "inventory.db") -> None:
        self.connection = sqlite3.connect(str(database_path))
        self.connection.row_factory = sqlite3.Row
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL CHECK (length(trim(name)) > 0),
                quantity INTEGER NOT NULL CHECK (quantity >= 0),
                price REAL NOT NULL CHECK (price >= 0)
            )
            """
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "Inventory":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    @staticmethod
    def _validate_name(name: str) -> str:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Product name cannot be empty.")
        return name.strip()

    @staticmethod
    def _validate_quantity(quantity: int) -> int:
        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise ValueError("Quantity must be a whole number.")
        if quantity < 0:
            raise ValueError("Quantity cannot be negative.")
        return quantity

    @staticmethod
    def _validate_price(price: int | float) -> float:
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            raise ValueError("Price must be a number.")
        validated_price = float(price)
        if not math.isfinite(validated_price) or validated_price < 0:
            raise ValueError("Price must be a finite, non-negative number.")
        return validated_price

    @staticmethod
    def _row_to_product(row: sqlite3.Row) -> dict[str, int | float | str]:
        return {
            "id": row["id"],
            "name": row["name"],
            "quantity": row["quantity"],
            "price": row["price"],
        }

    def add_product(self, name: str, quantity: int, price: int | float) -> int:
        validated_name = self._validate_name(name)
        validated_quantity = self._validate_quantity(quantity)
        validated_price = self._validate_price(price)
        cursor = self.connection.execute(
            "INSERT INTO products (name, quantity, price) VALUES (?, ?, ?)",
            (validated_name, validated_quantity, validated_price),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def get_product(self, product_id: int) -> dict[str, int | float | str] | None:
        row = self.connection.execute(
            "SELECT id, name, quantity, price FROM products WHERE id = ?",
            (product_id,),
        ).fetchone()
        return self._row_to_product(row) if row is not None else None

    def list_products(self) -> list[dict[str, int | float | str]]:
        rows = self.connection.execute(
            "SELECT id, name, quantity, price FROM products ORDER BY id"
        ).fetchall()
        return [self._row_to_product(row) for row in rows]

    def search_products(self, query: str) -> list[dict[str, int | float | str]]:
        query = query.strip()
        if not query:
            return []
        rows = self.connection.execute(
            """
            SELECT id, name, quantity, price
            FROM products
            WHERE CAST(id AS TEXT) = ? OR name LIKE ? COLLATE NOCASE
            ORDER BY id
            """,
            (query, f"%{query}%"),
        ).fetchall()
        return [self._row_to_product(row) for row in rows]

    def update_product(
        self,
        product_id: int,
        *,
        name: str | None = None,
        quantity: int | None = None,
        price: int | float | None = None,
    ) -> bool:
        updates: list[str] = []
        values: list[str | int | float] = []
        if name is not None:
            updates.append("name = ?")
            values.append(self._validate_name(name))
        if quantity is not None:
            updates.append("quantity = ?")
            values.append(self._validate_quantity(quantity))
        if price is not None:
            updates.append("price = ?")
            values.append(self._validate_price(price))
        if not updates:
            raise ValueError("Provide at least one field to update.")

        values.append(product_id)
        cursor = self.connection.execute(
            f"UPDATE products SET {', '.join(updates)} WHERE id = ?", values
        )
        self.connection.commit()
        return cursor.rowcount > 0

    def delete_product(self, product_id: int) -> bool:
        cursor = self.connection.execute(
            "DELETE FROM products WHERE id = ?", (product_id,)
        )
        self.connection.commit()
        return cursor.rowcount > 0

    def low_stock_products(
        self, threshold: int = DEFAULT_LOW_STOCK_THRESHOLD
    ) -> list[dict[str, int | float | str]]:
        threshold = self._validate_quantity(threshold)
        rows = self.connection.execute(
            """
            SELECT id, name, quantity, price
            FROM products
            WHERE quantity <= ?
            ORDER BY quantity, id
            """,
            (threshold,),
        ).fetchall()
        return [self._row_to_product(row) for row in rows]


def _read_product_id(input_fn: Callable[[str], str]) -> int:
    return int(input_fn("Product ID: ").strip())


def _print_products(
    products: list[dict[str, int | float | str]],
    output: Callable[[str], None],
) -> None:
    if not products:
        output("No products found.")
        return
    output("ID | Name | Quantity | Price")
    for product in products:
        output(
            f"{product['id']} | {product['name']} | "
            f"{product['quantity']} | ${product['price']:.2f}"
        )


def run_cli(
    inventory: Inventory,
    input_fn: Callable[[str], str] = input,
    output: Callable[[str], None] = print,
) -> None:
    """Run the interactive inventory menu."""
    while True:
        output(
            "\nStore Inventory\n"
            "1. Add product\n"
            "2. View all products\n"
            "3. Search products\n"
            "4. Update product\n"
            "5. Delete product\n"
            "6. Low-stock report\n"
            "0. Exit"
        )
        choice = input_fn("Choose an option: ").strip()
        if choice == "0":
            output("Goodbye.")
            return
        try:
            if choice == "1":
                name = input_fn("Product name: ")
                quantity = int(input_fn("Quantity: ").strip())
                price = float(input_fn("Price: ").strip())
                product_id = inventory.add_product(name, quantity, price)
                output(f"Product added with ID {product_id}.")
            elif choice == "2":
                _print_products(inventory.list_products(), output)
            elif choice == "3":
                query = input_fn("Search by product name or ID: ")
                _print_products(inventory.search_products(query), output)
            elif choice == "4":
                product_id = _read_product_id(input_fn)
                name = input_fn("New name (leave blank to keep current): ").strip()
                quantity_text = input_fn(
                    "New quantity (leave blank to keep current): "
                ).strip()
                price_text = input_fn("New price (leave blank to keep current): ").strip()
                updated = inventory.update_product(
                    product_id,
                    name=name or None,
                    quantity=int(quantity_text) if quantity_text else None,
                    price=float(price_text) if price_text else None,
                )
                output("Product updated." if updated else "Product not found.")
            elif choice == "5":
                product_id = _read_product_id(input_fn)
                confirmation = input_fn(
                    f"Delete product {product_id}? (y/N): "
                ).strip().lower()
                if confirmation == "y":
                    deleted = inventory.delete_product(product_id)
                    output("Product deleted." if deleted else "Product not found.")
                else:
                    output("Deletion cancelled.")
            elif choice == "6":
                threshold_text = input_fn(
                    f"Low-stock threshold "
                    f"(blank for {DEFAULT_LOW_STOCK_THRESHOLD}): "
                ).strip()
                threshold = (
                    int(threshold_text)
                    if threshold_text
                    else DEFAULT_LOW_STOCK_THRESHOLD
                )
                _print_products(inventory.low_stock_products(threshold), output)
            else:
                output("Invalid option. Choose a number from 0 to 6.")
        except (ValueError, sqlite3.Error) as error:
            output(f"Error: {error}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage store inventory.")
    parser.add_argument(
        "--db",
        type=Path,
        default=Path("inventory.db"),
        help="SQLite database file (default: inventory.db)",
    )
    arguments = parser.parse_args()
    with Inventory(arguments.db) as inventory:
        run_cli(inventory)


if __name__ == "__main__":
    main()
