"""Test the pdf2text boundaries without a renderer, OCR engine or filesystem writes."""

import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, call, patch


class Pdf2TextTests(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).with_name("script.py")
        spec = importlib.util.spec_from_file_location("pdf_converter", source)
        self.script = importlib.util.module_from_spec(spec)
        dependency_names = (
            "PIL", "pytesseract", "mutagen", "mutagen.mp3",
            "moviepy", "moviepy.editor", "gtts", "pdf2image",
        )
        with patch.dict(sys.modules, {name: Mock() for name in dependency_names}):
            spec.loader.exec_module(self.script)
        self.io = Mock()
        self.script.convert_from_path = self.io.render
        self.script.Image = self.io.image
        self.script.pytesseract = self.io.ocr
        self.script.os = self.io.files
        output = patch("builtins.print")
        output.start()
        self.addCleanup(output.stop)

    def check_document(self, path, filenames, ocr_text, expected):
        self.io.render.return_value = [self.io.page for _ in filenames]
        images = [object() for _ in filenames]
        self.io.image.open.side_effect = images
        self.io.ocr.image_to_string.side_effect = ocr_text
        actual = self.script.pdf2text(path)
        self.log_result(path, expected, actual)
        self.assertEqual(actual, expected)
        expected_calls = [call.render(path, 500)]
        expected_calls.extend(call.page.save(name, "JPEG") for name in filenames)
        for name, image in zip(filenames, images):
            expected_calls.extend([call.image.open(name), call.ocr.image_to_string(image)])
        expected_calls.extend(call.files.remove(name) for name in filenames)
        self.assertEqual(self.io.mock_calls, expected_calls)

    def log_result(self, path, expected, actual):
        sys.stdout.write(f"{path!r}: expected={expected!r}; actual={actual!r}\n")

    def test_one_page(self):
        self.check_document("single.pdf", ["page_1.jpg"], ["Hello"], "Hello")

    def test_multiple_pages_preserve_order_and_join_split_words(self):
        self.check_document(
            "chapter.pdf", ["page_1.jpg", "page_2.jpg"],
            ["Arg-\n", "ument.\n"], "Argument.\n",
        )

    def test_empty_ocr_on_one_page(self):
        self.check_document("blank.pdf", ["page_1.jpg"], [""], "")

    def test_renderer_returning_no_pages(self):
        self.check_document("no-pages.pdf", [], [], "")

    def test_renderer_failure_is_propagated_before_any_page_io(self):
        error = OSError("missing.pdf")
        self.io.render.side_effect = error
        with self.assertRaises(OSError) as caught:
            self.script.pdf2text("missing.pdf")
        self.log_result("missing.pdf", error, caught.exception)
        self.assertIs(caught.exception, error)
        self.assertEqual(self.io.mock_calls, [call.render("missing.pdf", 500)])
