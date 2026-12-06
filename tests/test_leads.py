"""Unit tests for the deterministic lead extractors. Run: python -m unittest discover tests"""

import unittest

from engine.config import ROOT, TenantConfig
from engine.nodes.leads import extract_branches, extract_phones, normalize_phone
from engine.text import lang_mode_of, script_of

TENANT = TenantConfig.load(ROOT / "business_profile.json", ROOT / "config" / "branch_aliases.json")


def phones(msg: str) -> list[str]:
    return [c.value for c in extract_phones(msg, TENANT) if c.accepted]


def branches(msg: str) -> list[str]:
    return [c.value for c in extract_branches(msg, TENANT) if c.accepted]


class PhoneTests(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(phones("my number is 9841234567"), ["9841234567"])

    def test_separators_and_emoji(self):
        self.assertEqual(phones("Call me on 98-41-22-33-44 after 5pm"), ["9841223344"])
        self.assertEqual(phones("मेरो number 984 - 102 - 3344 ho"), ["9841023344"])
        self.assertEqual(phones("98 41 📞 23 45 67"), ["9841234567"])

    def test_devanagari_digits(self):
        self.assertEqual(phones("मेरो नम्बर ९८४१२३४५६७ हो"), ["9841234567"])

    def test_words_romanized_with_trailing_chha(self):
        # trailing "ho"; and "chha" inside the run means 6
        self.assertEqual(phones("mero number nau aath char ek do teen char panch chha sat ho"), ["9841234567"])

    def test_words_devanagari(self):
        self.assertEqual(phones("नौ आठ चार एक दुई तीन चार पाँच छ सात"), ["9841234567"])

    def test_country_code(self):
        self.assertEqual(phones("+977 9812345678"), ["9812345678"])

    def test_rejects_invalid(self):
        self.assertEqual(phones("my number is 1234567890"), [])
        self.assertEqual(phones("Order id 7781920334 - I paid yesterday"), [])
        self.assertEqual(phones("सदस्यता नम्बर PF-20481"), [])

    def test_rejects_business_numbers(self):
        self.assertEqual(phones("I'll whatsapp 9801122334"), [])
        self.assertEqual(phones("or call 01-4512300"), [])

    def test_prices_are_not_phones(self):
        self.assertEqual(phones("can u do 60000 for 1 year, or NPR 75,000"), [])

    def test_landline(self):
        self.assertEqual(normalize_phone("014412345"), "014412345")


class BranchTests(unittest.TestCase):
    def test_romanized_and_suffix(self):
        self.assertEqual(branches("sauna thamel ma cha ki chhaina?"), ["Thamel"])
        self.assertEqual(branches("thamelma join garchu"), ["Thamel"])

    def test_devanagari_with_postposition(self):
        self.assertEqual(branches("म झम्सिखेल शाखामा प्रिमियम लिन चाहन्छु"), ["Jhamsikhel"])
        self.assertEqual(branches("आइतबार बालुवाटार शाखा खुल्छ?"), ["Baluwatar"])

    def test_two_branches_is_no_preference(self):
        self.assertEqual(branches("is Thamel or Baluwatar closer?"), [])

    def test_no_branch(self):
        self.assertEqual(branches("Which branch has the spin studio?"), [])


class ScriptTests(unittest.TestCase):
    def test_modes(self):
        self.assertEqual(lang_mode_of("Is there car parking at the Thamel branch?"), "en")
        self.assertEqual(lang_mode_of("aaitabar thamel khulcha?"), "ne_latin")
        self.assertEqual(lang_mode_of("सौना कुन शाखामा छ?"), "ne_deva")
        self.assertEqual(script_of("Hello, म Plus plan बारे सोध्न चाहन्छु - monthly कति पर्छ?"), "mixed")


if __name__ == "__main__":
    unittest.main()
