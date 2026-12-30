import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gui import InventoryApp
from inventory import Inventory


class FakeEntry:
    def __init__(self, value: str = "") -> None:
        self.value = value

    def get(self) -> str:
        return self.value

    def delete(self, _start: int, _end: str) -> None:
        self.value = ""

    def insert(self, _index: int, value: str) -> None:
        self.value = value


class FakeTable:
    def __init__(self) -> None:
        self.rows: dict[str, dict[str, object]] = {}
        self.selected: tuple[str, ...] = ()

    def get_children(self) -> tuple[str, ...]:
        return tuple(self.rows)

    def delete(self, item: str) -> None:
        del self.rows[item]

    def insert(
        self, _parent: str, _position: str, *, iid: str, values: tuple[object, ...]
    ) -> None:
        self.rows[iid] = {"values": values}

    def selection(self) -> tuple[str, ...]:
        return self.selected


class FakeLabel:
    def configure(self, *, text: str) -> None:
        self.text = text


class InventoryGuiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        database_path = Path(self.temporary_directory.name) / "gui_test.db"
        self.inventory = Inventory(database_path)
        self.app = InventoryApp.__new__(InventoryApp)
        self.app.root = None
        self.app.inventory = self.inventory
        self.app.name_entry = FakeEntry()
        self.app.quantity_entry = FakeEntry()
        self.app.price_entry = FakeEntry()
        self.app.search_entry = FakeEntry()
        self.app.threshold_entry = FakeEntry("5")
        self.app.table = FakeTable()
        self.app.status_label = FakeLabel()

    def tearDown(self) -> None:
        self.inventory.close()
        self.temporary_directory.cleanup()

    def test_add_search_and_low_stock_buttons(self) -> None:
        self.app.name_entry.value = "Blue Pen"
        self.app.quantity_entry.value = "3"
        self.app.price_entry.value = "1.25"
        self.app.add_product()
        self.app.name_entry.value = "Notebook"
        self.app.quantity_entry.value = "12"
        self.app.price_entry.value = "2.50"
        self.app.add_product()

        self.app.search_entry.value = "PEN"
        self.app.search_products()
        self.assertEqual(len(self.app.table.rows), 1)
        self.assertEqual(next(iter(self.app.table.rows.values()))["values"][1], "Blue Pen")

        self.app.show_low_stock()
        self.assertEqual(len(self.app.table.rows), 1)
        self.assertIn("threshold: 5", self.app.status_label.text)

    def test_update_and_delete_selected_product(self) -> None:
        product_id = self.inventory.add_product("Tea", 4, 3.0)
        self.app.table.selected = (str(product_id),)
        self.app.name_entry.value = "Green Tea"
        self.app.quantity_entry.value = "8"
        self.app.price_entry.value = "3.50"

        self.app.update_product()
        self.assertEqual(
            self.inventory.get_product(product_id),
            {"id": product_id, "name": "Green Tea", "quantity": 8, "price": 3.5},
        )

        with patch("gui.messagebox.askyesno", return_value=True):
            self.app.delete_product()
        self.assertIsNone(self.inventory.get_product(product_id))


if __name__ == "__main__":
    unittest.main()
