"""Compare the scraper's printed output with a fixed reference table."""

from contextlib import redirect_stdout
from dataclasses import dataclass, field
import importlib.util
from io import StringIO
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


# Each outline entry is (title, children). Expected tuples are reviewed by hand.
CASES = (
    ("empty page", (), ()),
    ("single career heading", (("Club career", ()),), ("Club career",)),
    ("unrelated heading", (("Early life", ()),), ()),
    ("case mismatch", (("club career", ()),), ()),
    ("title with suffix", (("Club career and loans", ()),), ("Club career and loans",)),
    ("title with prefix", (("Senior Club career", ()),), ("Senior Club career",)),
    ("one club", (("Club career", (("Arsenal", ()),)),), ("Club career", "Arsenal")),
    ("two clubs", (("Club career", (("Lyon", ()), ("Roma", ()))),),
     ("Club career", "Lyon", "Roma")),
    ("club order reversed", (("Club career", (("Roma", ()), ("Lyon", ()))),),
     ("Club career", "Roma", "Lyon")),
    ("duplicate clubs", (("Club career", (("Lyon", ()), ("Lyon", ()))),),
     ("Club career", "Lyon", "Lyon")),
    ("club and loan", (("Club career", (("Lyon", (("Loan", ()),)),)),),
     ("Club career", "Lyon", "Loan")),
    ("two loan entries", (("Club career", (("Lyon", (("Loan A", ()), ("Loan B", ()))),)),),
     ("Club career", "Lyon", "Loan A", "Loan B")),
    ("depth limit", (("Club career", (("Lyon", (("Loan", (("Season", ()),)),)),)),),
     ("Club career", "Lyon", "Loan")),
    ("noncareer child", (("International career", (("Under 21", ()),)),), ("Under 21",)),
    ("noncareer grandchild", (("Early life", (("Youth", (("Academy", ()),)),)),),
     ("Youth", "Academy")),
    ("career before other heading", (("Club career", ()), ("Honours", ())), ("Club career",)),
    ("other heading before career", (("Honours", ()), ("Club career", ())), ("Club career",)),
    ("multiple career headings", (("Club career", ()), ("Club career as manager", ())),
     ("Club career", "Club career as manager")),
    ("empty child title", (("Club career", (("", ()),)),), ("Club career", "")),
    ("career beside noncareer subtree",
     (("Early life", (("Youth", ()),)), ("Club career", (("Roma", ()),))),
     ("Youth", "Club career", "Roma")),
)


@dataclass
class Section:
    title: str
    sections: list["Section"] = field(default_factory=list)


def make_sections(outline):
    return [Section(title, make_sections(children)) for title, children in outline]


class ScraperReferenceTests(unittest.TestCase):
    def test_execute_matches_reference(self):
        for name, outline, expected_lines in CASES:
            with self.subTest(name=name):
                expected = "".join(line + "\n" for line in expected_lines)
                for _ in range(2):
                    self.check_page(name, outline, expected)

    def check_page(self, name, outline, expected):
        sections = make_sections(outline)
        page = SimpleNamespace(text="<p>Fixture</p>", sections=sections)
        wikipedia = Mock()
        wikipedia.return_value.page.return_value = page
        parser = Mock()
        html_format = object()
        dependencies = {
            "pandas": Mock(),
            "requests": Mock(),
            "bs4": SimpleNamespace(BeautifulSoup=parser),
            "wikipediaapi": SimpleNamespace(
                Wikipedia=wikipedia, ExtractFormat=SimpleNamespace(HTML=html_format)
            ),
        }
        source = Path(__file__).with_name("main.py")
        spec = importlib.util.spec_from_file_location("club_info", source)
        scraper_module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, dependencies):
            spec.loader.exec_module(scraper_module)
        output = StringIO()
        with redirect_stdout(output):
            scraper = scraper_module.myScraper("Example Player")
            result = scraper.execute()
        actual = output.getvalue()
        print(f"{name}: input={outline!r}, expected={expected!r}, actual={actual!r}, return={result!r}")
        self.assertEqual(actual, expected)
        self.assertIsNone(result)
        self.assertEqual(sections, make_sections(outline))
        wikipedia.assert_called_once_with("en", extract_format=html_format)
        wikipedia.return_value.page.assert_called_once_with("Example Player")
        parser.assert_called_once_with("<p>Fixture</p>", "lxml")
