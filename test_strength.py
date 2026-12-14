import unittest
from strength import analyze


class TestAnalyze(unittest.TestCase):

    def test_common_password_rejected(self):
        result = analyze("password")
        self.assertTrue(result["rejected"])
        self.assertEqual(result["reason"], "common")
        self.assertEqual(result["level"], "Rejected")

    def test_phone_number_rejected(self):
        result = analyze("9876543210")
        self.assertTrue(result["rejected"])
        self.assertEqual(result["reason"], "phone")

    def test_phone_with_country_code_rejected(self):
        result = analyze("+91 98765 43210")
        self.assertTrue(result["rejected"])
        self.assertEqual(result["reason"], "phone")

    def test_numbers_only_rejected(self):
        result = analyze("4829")
        self.assertTrue(result["rejected"])
        self.assertEqual(result["reason"], "numbers")

    def test_strong_password_accepted(self):
        result = analyze("Correct-Horse-9-Battery")
        self.assertFalse(result["rejected"])
        self.assertIn(result["level"], ("Good", "Strong"))

    def test_short_password_is_weak(self):
        result = analyze("Ab1!")
        self.assertFalse(result["rejected"])
        self.assertEqual(result["level"], "Very weak")
        self.assertTrue(any("Too short" in i for i in result["issues"]))

    def test_repeated_characters_flagged(self):
        result = analyze("aaaBBB111!!!")
        self.assertTrue(any("repeated" in i for i in result["issues"]))

    def test_sequence_flagged(self):
        result = analyze("Xq7abcZp!wL")
        self.assertTrue(any("sequence" in i for i in result["issues"]))

    def test_missing_requirements_give_suggestions(self):
        result = analyze("onlylowercase")
        self.assertIn("No uppercase letters.", result["issues"])
        self.assertIn("No numbers.", result["issues"])
        self.assertIn("No special characters.", result["issues"])


if __name__ == "__main__":
    unittest.main()
