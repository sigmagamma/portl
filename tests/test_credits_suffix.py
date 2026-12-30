import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.text_tools import TextTools, build_upsert_affixes, read_translation_from_csv


class TestUpsertSuffix(unittest.TestCase):
    def test_build_upsert_affixes(self):
        self.assertEqual(build_upsert_affixes({}), ("", ""))
        self.assertEqual(build_upsert_affixes({"speaker": "", "suffix": ""}), ("", ""))
        self.assertEqual(
            build_upsert_affixes({"speaker": "title", "suffix": ""}),
            ('\t\t"title"\t\t"', '"'),
        )
        self.assertEqual(
            build_upsert_affixes({"speaker": "", "suffix": "CreditsText"}),
            ("", '\t\t"CreditsText"'),
        )
        self.assertEqual(
            build_upsert_affixes({"speaker": "title", "suffix": "CreditsText"}),
            ('\t\t"title"\t\t"', '"\t\t"CreditsText"'),
        )
    def _run_translate_from_csv(self, csv_content, source_content, language="hebrew"):
        with TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            csv_path = tmp / "translation.csv"
            source_path = tmp / "source.txt"
            dest_path = tmp / "dest.txt"

            csv_path.write_text(csv_content, encoding="utf-8")
            source_path.write_text(source_content, encoding="utf-8")

            translated_lines, _ = read_translation_from_csv(
                str(csv_path), gender=None, store="Steam", gameos="WIN"
            )
            tools = TextTools(
                str(source_path),
                str(dest_path),
                translated_lines,
                is_captions=False,
                max_chars_before_break=35,
                total_chars_in_line=None,
                language=language,
                source_encoding="utf-8",
                insert_newlines=False,
            )
            tools.translate()
            return dest_path.read_text(encoding="utf-8")

    def test_upsert_with_suffix_without_speaker_hebrew(self):
        csv_content = (
            "number,linetext,original,actual translation,speaker,suffix\n"
            'upsert_1,},},"""תרגום לעברית""",,CreditsText\n'
        )
        source_content = '"Credits"\n{\n}\n'
        result = self._run_translate_from_csv(csv_content, source_content, language="hebrew")
        self.assertEqual(
            result,
            '"Credits"\n{\n"תירבעל םוגרת"\t\t"CreditsText"\n',
        )

    def test_upsert_with_suffix_without_speaker_arabic(self):
        csv_content = (
            "number,linetext,original,actual translation,speaker,suffix\n"
            'upsert_1,},},"""ترجمة عربية""",,CreditsOutroText\n'
        )
        source_content = '"Credits"\n{\n}\n'
        result = self._run_translate_from_csv(csv_content, source_content, language="uarabic")
        self.assertEqual(
            result,
            '"Credits"\n{\n"ﺔﻴﺑﺮﻋ ﺔﻤﺟﺮﺗ"\t\t"CreditsOutroText"\n',
        )

    def test_upsert_with_speaker_without_suffix_preserves_closing_quote(self):
        # Portal 2 extras style: speaker is set, suffix column is blank
        csv_content = (
            "number,linetext,original,actual translation,speaker,suffix\n"
            'upsert_1,},},שלום עולם,title,\n'
        )
        source_content = '"Extras"\n{\n}\n'
        result = self._run_translate_from_csv(csv_content, source_content, language="hebrew")
        self.assertEqual(
            result,
            '"Extras"\n{\n\t\t"title"\t\t"םלוע םולש"\n',
        )

    def test_upsert_with_speaker_and_no_suffix_column(self):
        # Older CSVs without a suffix column must continue to work identically
        csv_content = (
            "number,linetext,original,actual translation,speaker\n"
            "upsert_1,},},שלום עולם,title\n"
        )
        source_content = '"Extras"\n{\n}\n'
        result = self._run_translate_from_csv(csv_content, source_content, language="hebrew")
        self.assertEqual(
            result,
            '"Extras"\n{\n\t\t"title"\t\t"םלוע םולש"\n',
        )

    def test_upsert_with_both_speaker_and_suffix(self):
        csv_content = (
            "number,linetext,original,actual translation,speaker,suffix\n"
            "upsert_1,},},שלום עולם,title,CreditsText\n"
        )
        source_content = '"Credits"\n{\n}\n'
        result = self._run_translate_from_csv(csv_content, source_content, language="hebrew")
        self.assertEqual(
            result,
            '"Credits"\n{\n\t\t"title"\t\t"םלוע םולש"\t\t"CreditsText"\n',
        )

    def test_upsert_without_speaker_or_suffix_and_regular_line(self):
        csv_content = (
            "number,linetext,original,actual translation,not reversed,speaker,suffix\n"
            "2,,Hello,שלום,,,\n"
            "upsert_1,},},,,},,\n"
        )
        source_content = '"Credits"\n"Hello"\n}\n'
        result = self._run_translate_from_csv(csv_content, source_content, language="hebrew")
        self.assertEqual(
            result,
            '"Credits"\n"םולש"\n}\n',
        )

    def test_multi_upsert_with_suffix_and_closing_brace(self):
        csv_content = (
            "number,linetext,original,actual translation,not reversed,speaker,suffix,multi\n"
            'upsert_1,},},"""שורה ראשונה""",,,CreditsText,TRUE\n'
            'upsert_2,},},"""שורה שניה""",,,CreditsOutro,TRUE\n'
            "upsert_3,},},,},,,,\n"
        )
        source_content = '"Credits"\n{\n}\n'
        result = self._run_translate_from_csv(csv_content, source_content, language="hebrew")
        self.assertEqual(
            result,
            '"Credits"\n{\n'
            '"הנושאר הרוש"\t\t"CreditsText"\n'
            '"הינש הרוש"\t\t"CreditsOutro"\n'
            '}\n',
        )


if __name__ == "__main__":
    unittest.main()
