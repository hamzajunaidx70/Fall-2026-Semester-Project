"""Simple Tkinter interface for the store inventory."""

import argparse
import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from inventory import DEFAULT_LOW_STOCK_THRESHOLD, Inventory


class InventoryApp:
    """Build the window and connect its buttons to Inventory operations."""

    def __init__(self, root: tk.Tk, inventory: Inventory) -> None:
        self.root = root
        self.inventory = inventory
        self.root.title("Store Inventory Management")
        self.root.geometry("760x500")

        # Product details are shared by the Add and Update buttons.
        form = ttk.LabelFrame(root, text="Product details", padding=10)
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Name").grid(row=0, column=0, sticky="w")
        self.name_entry = ttk.Entry(form, width=24)
        self.name_entry.grid(row=1, column=0, padx=(0, 10), sticky="ew")

        ttk.Label(form, text="Quantity").grid(row=0, column=1, sticky="w")
        self.quantity_entry = ttk.Entry(form, width=12)
        self.quantity_entry.grid(row=1, column=1, padx=(0, 10), sticky="ew")

        ttk.Label(form, text="Price").grid(row=0, column=2, sticky="w")
        self.price_entry = ttk.Entry(form, width=12)
        self.price_entry.grid(row=1, column=2, padx=(0, 10), sticky="ew")

        ttk.Button(form, text="Add", command=self.add_product).grid(
            row=1, column=3, padx=3
        )
        ttk.Button(form, text="Update selected", command=self.update_product).grid(
            row=1, column=4, padx=3
        )
        ttk.Button(form, text="Delete selected", command=self.delete_product).grid(
            row=1, column=5, padx=3
        )

        # Search and low-stock controls are kept above the product table.
        controls = ttk.Frame(root, padding=(10, 0))
        controls.pack(fill="x", pady=(0, 10))
        ttk.Label(controls, text="Search name or ID").pack(side="left")
        self.search_entry = ttk.Entry(controls, width=22)
        self.search_entry.pack(side="left", padx=5)
        ttk.Button(controls, text="Search", command=self.search_products).pack(
            side="left"
        )
        ttk.Button(controls, text="Show all", command=self.show_all_products).pack(
            side="left", padx=5
        )
        ttk.Label(controls, text="Low-stock threshold").pack(side="left", padx=(15, 0))
        self.threshold_entry = ttk.Entry(controls, width=5)
        self.threshold_entry.insert(0, str(DEFAULT_LOW_STOCK_THRESHOLD))
        self.threshold_entry.pack(side="left", padx=5)
        ttk.Button(
            controls, text="Low-stock report", command=self.show_low_stock
        ).pack(side="left")

        table_frame = ttk.Frame(root, padding=(10, 0))
        table_frame.pack(fill="both", expand=True)
        columns = ("id", "name", "quantity", "price")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings")
        for column, heading, width in (
            ("id", "ID", 70),
            ("name", "Name", 300),
            ("quantity", "Quantity", 120),
            ("price", "Price", 120),
        ):
            self.table.heading(column, text=heading)
            self.table.column(column, width=width, anchor="w")
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.table.yview
        )
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.table.bind("<<TreeviewSelect>>", self.load_selected_product)

        self.status_label = ttk.Label(root, text="Ready", anchor="w", padding=10)
        self.status_label.pack(fill="x")
        self.show_all_products()

    def _display_products(self, products: list[dict[str, int | float | str]]) -> None:
        """Replace the table rows with the products returned from the database."""
        for item in self.table.get_children():
            self.table.delete(item)
        for product in products:
            self.table.insert(
                "",
                "end",
                iid=str(product["id"]),
                values=(
                    product["id"],
                    product["name"],
                    product["quantity"],
                    f"{product['price']:.2f}",
                ),
            )
        self.status_label.configure(text=f"{len(products)} product(s) shown")

    def _show_error(self, error: Exception) -> None:
        messagebox.showerror("Inventory error", str(error), parent=self.root)

    def _selected_product_id(self) -> int | None:
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning(
                "Select a product", "Select a product in the table first.", parent=self.root
            )
            return None
        return int(selected[0])

    def _read_product_fields(self) -> tuple[str, int, float]:
        name = self.name_entry.get().strip()
        quantity = int(self.quantity_entry.get().strip())
        price = float(self.price_entry.get().strip())
        return name, quantity, price

    def add_product(self) -> None:
        try:
            name, quantity, price = self._read_product_fields()
            product_id = self.inventory.add_product(name, quantity, price)
            self.show_all_products()
            self.status_label.configure(text=f"Added product {product_id}")
        except (ValueError, sqlite3.Error) as error:
            self._show_error(error)

    def update_product(self) -> None:
        product_id = self._selected_product_id()
        if product_id is None:
            return
        try:
            name, quantity, price = self._read_product_fields()
            if self.inventory.update_product(
                product_id, name=name, quantity=quantity, price=price
            ):
                self.show_all_products()
                self.status_label.configure(text=f"Updated product {product_id}")
            else:
                messagebox.showinfo(
                    "Product not found", "That product no longer exists.", parent=self.root
                )
                self.show_all_products()
        except (ValueError, sqlite3.Error) as error:
            self._show_error(error)

    def delete_product(self) -> None:
        product_id = self._selected_product_id()
        if product_id is None:
            return
        if not messagebox.askyesno(
            "Confirm delete",
            f"Delete product {product_id}?",
            parent=self.root,
        ):
            return
        try:
            if self.inventory.delete_product(product_id):
                self.show_all_products()
                self.status_label.configure(text=f"Deleted product {product_id}")
            else:
                messagebox.showinfo(
                    "Product not found", "That product no longer exists.", parent=self.root
                )
                self.show_all_products()
        except sqlite3.Error as error:
            self._show_error(error)

    def search_products(self) -> None:
        try:
            query = self.search_entry.get()
            self._display_products(self.inventory.search_products(query))
        except sqlite3.Error as error:
            self._show_error(error)

    def show_low_stock(self) -> None:
        try:
            threshold = int(self.threshold_entry.get().strip())
            products = self.inventory.low_stock_products(threshold)
            self._display_products(products)
            self.status_label.configure(text=f"Low-stock products (threshold: {threshold})")
        except (ValueError, sqlite3.Error) as error:
            self._show_error(error)

    def show_all_products(self) -> None:
        try:
            self._display_products(self.inventory.list_products())
        except sqlite3.Error as error:
            self._show_error(error)

    def load_selected_product(self, _event: tk.Event) -> None:
        """Copy the selected table row into the form for editing."""
        selected = self.table.selection()
        if not selected:
            return
        product = self.inventory.get_product(int(selected[0]))
        if product is None:
            return
        for entry, value in (
            (self.name_entry, product["name"]),
            (self.quantity_entry, product["quantity"]),
            (self.price_entry, product["price"]),
        ):
            entry.delete(0, tk.END)
            entry.insert(0, str(value))


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage store inventory with a GUI.")
    parser.add_argument(
        "--db",
        type=Path,
        default=Path("inventory.db"),
        help="SQLite database file (default: inventory.db)",
    )
    arguments = parser.parse_args()
    root = tk.Tk()
    with Inventory(arguments.db) as inventory:
        InventoryApp(root, inventory)
        root.mainloop()


if __name__ == "__main__":
    main()
