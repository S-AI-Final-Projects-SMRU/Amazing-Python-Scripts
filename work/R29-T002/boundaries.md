# pdf2text input boundaries

Source references use the original line numbers in `Pdf2Video_Converter/script.py`. The function accepts a path that the renderer can open and returns a string. It uses the working directory for generated JPEGs.

| Case | Fixture | Expected result | Source |
| --- | --- | --- | --- |
| Smallest supported PDF | `single.pdf`, one rendered page with OCR `Hello` | `Hello`, then the page image is removed | Lines 15, 17–28, 33–47 |
| Ordinary PDF | `chapter.pdf`, OCR fragments `"Arg-\n"` and `"ument.\n"` | `"Argument.\n"`, images removed in page order | Lines 20–47 |
| Rendered page with no recognized text | `blank.pdf`, one page with empty OCR | Empty string, image removed | Lines 24, 30–47 |
| Renderer returns no pages | `no-pages.pdf`, simulated empty renderer response | Empty string, no page I/O | Lines 17–20, 28–47 |
| Path rejected by the renderer | `missing.pdf`, simulated renderer exception | Same dependency exception, no page I/O | Line 15 |

Zero rendered pages is a dependency response covered by the test. A file that the renderer cannot open is outside the supported PDF input domain. The function defines no separate path validation or error type.
