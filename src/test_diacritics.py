import unittest

from src.text_tools import TextTools


class TestDiacritics(unittest.TestCase):
    def setUp(self):
        tools = TextTools(None, None, {}, False, None, None, 'hebrew', 'utf-8')
        self.rearrange = tools.rearrange_multiple_lines

    def test_hebrew_marks_keep_their_base_and_order(self):
        self.assertEqual(
            self.rearrange('ש\u05b8\u05c1לו\u05b9ם!', None, None, 'hebrew'),
            '!םו\u05b9לש\u05b8\u05c1 <cr>',
        )

    def test_attached_tag_and_final_mark(self):
        self.assertEqual(
            self.rearrange('<clr:1>מ\u05b6ל\u05b6ך\u05b0', None, None, 'hebrew'),
            '<clr:1>ך\u05b0ל\u05b6מ\u05b6 <cr>',
        )

    def test_arabic_marks_survive_joining(self):
        # Final teh with kasra, initial beh with shadda and fatha.
        self.assertEqual(
            self.rearrange('ب\u0651\u064eت\u0650', None, None, 'uarabic'),
            '\ufe96\u0650\ufe91\u0651\u064e <cr>',
        )

    def test_marked_lam_and_alef_keep_separate_bases(self):
        # The unmarked word still uses the default lam-alef ligature.
        self.assertEqual(
            self.rearrange('لا ل\u064eا', None, None, 'uarabic'),
            '\ufe8e\ufedf\u064e \ufefb <cr>',
        )

    def test_marks_do_not_change_wrapping_or_padding(self):
        self.assertEqual(
            self.rearrange('א\u05b8ב ג\u05bcד', 7, 8, 'hebrew'),
            '  דג\u05bc בא\u05b8 <cr>',
        )

    def test_latin_accent_next_to_hebrew(self):
        self.assertEqual(
            self.rearrange('Cafe\u0301ש\u05b8\u05c1', None, None, 'hebrew'),
            'Cafe\u0301ש\u05b8\u05c1 <cr>',
        )
