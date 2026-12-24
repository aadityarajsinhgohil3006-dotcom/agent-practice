import unittest
from tools import apply_discount, check_stock, get_price


class TestStoreTools(unittest.TestCase):
    def test_get_price_found(self):
        result = get_price("Laptop")
        self.assertTrue(result["ok"])
        self.assertEqual(result["price"], 1000)

    def test_get_price_missing(self):
        result = get_price("phone")
        self.assertFalse(result["ok"])

    def test_check_stock_out_of_stock(self):
        result = check_stock("mouse")
        self.assertTrue(result["ok"])
        self.assertEqual(result["in_stock"], 0)

    def test_apply_discount_valid(self):
        result = apply_discount(1000, 20)
        self.assertTrue(result["ok"])
        self.assertEqual(result["final_price"], 800.0)

    def test_apply_discount_invalid(self):
        result = apply_discount(1000, 150)
        self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()