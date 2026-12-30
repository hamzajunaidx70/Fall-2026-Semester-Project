import math
import tempfile
import unittest
from pathlib import Path

from inventory import Inventory


class InventoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        database_path = Path(self.temporary_directory.name) / "test_inventory.db"
        self.inventory = Inventory(database_path)

    def tearDown(self) -> None:
        self.inventory.close()
        self.temporary_directory.cleanup()

    def test_add_and_get_product(self) -> None:
        product_id = self.inventory.add_product("  Apples  ", 12, 1.25)

        self.assertEqual(
            self.inventory.get_product(product_id),
            {"id": product_id, "name": "Apples", "quantity": 12, "price": 1.25},
        )

    def test_search_matches_name_without_case_and_exact_id(self) -> None:
        first_id = self.inventory.add_product("Green Apples", 8, 2.0)
        self.inventory.add_product("Red Pears", 4, 3.0)

        self.assertEqual(
            [product["id"] for product in self.inventory.search_products("APPLE")],
            [first_id],
        )
        self.assertEqual(
            [product["id"] for product in self.inventory.search_products(str(first_id))],
            [first_id],
        )

    def test_update_changes_only_requested_fields(self) -> None:
        product_id = self.inventory.add_product("Tea", 5, 4.5)

        self.assertTrue(self.inventory.update_product(product_id, quantity=7))
        self.assertEqual(
            self.inventory.get_product(product_id),
            {"id": product_id, "name": "Tea", "quantity": 7, "price": 4.5},
        )
        self.assertFalse(self.inventory.update_product(999, quantity=7))

    def test_delete_product(self) -> None:
        product_id = self.inventory.add_product("Coffee", 3, 8)

        self.assertTrue(self.inventory.delete_product(product_id))
        self.assertIsNone(self.inventory.get_product(product_id))
        self.assertFalse(self.inventory.delete_product(product_id))

    def test_low_stock_includes_items_at_threshold(self) -> None:
        low_id = self.inventory.add_product("Low", 5, 1)
        self.inventory.add_product("Plenty", 6, 1)

        self.assertEqual(
            [product["id"] for product in self.inventory.low_stock_products(5)],
            [low_id],
        )

    def test_invalid_product_values_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.inventory.add_product(" ", 1, 1)
        with self.assertRaises(ValueError):
            self.inventory.add_product("Valid", -1, 1)
        with self.assertRaises(ValueError):
            self.inventory.add_product("Valid", 1, math.inf)
        with self.assertRaises(ValueError):
            self.inventory.update_product(1)


if __name__ == "__main__":
    unittest.main()
