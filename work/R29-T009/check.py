"""Run regression tests, then measure the function with external output mocked."""

from collections import Counter
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys
from time import perf_counter_ns
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Speak-like-Yoda"


def measure(yoda):
    for size in (256, 2048, 16384):
        times = []
        for repeat in range(5):
            seed = 29009 + repeat
            fixture = Random(seed)
            words = [fixture.choice(("hello", "there", "friend", "i'm"))
                     for _ in range(size)]
            sentence = ", ".join(word.upper() for word in words) + "!"
            output = []
            with (
                patch.object(yoda, "random", Random(seed)),
                patch.object(yoda, "print", output.append, create=True),
            ):
                start = perf_counter_ns()
                result = yoda.speak_like_yoda(sentence)
                elapsed = perf_counter_ns() - start
            if len(output) != 2 or output[0] != "\nYour Yodenglish sentence: ":
                raise AssertionError(f"Unexpected output shape or heading: {output!r}")
            expected = Counter(words)
            actual = Counter(output[1].lower().split())
            if actual != expected or output[1] != output[1].capitalize() or result is not None:
                raise AssertionError(f"seed={seed} expected={expected!r} actual={actual!r}")
            print(f"words={size} characters={len(sentence)} seed={seed} "
                  f"expected={dict(sorted(expected.items()))!r} "
                  f"actual={dict(sorted(actual.items()))!r} return={result!r}")
            times.append(elapsed / 1000)
        print(f"words={size}: median={median(times):.1f} us, "
              f"range={min(times):.1f}–{max(times):.1f} us")


if __name__ == "__main__":
    args = ["-B", "-u", "-m", "unittest", "discover", "-s", "Speak-like-Yoda",
            "-p", "test_speak_like_yoda.py", "-v"]
    print(
        "Speak_Like_yoda.py baseline lines 9 and 12–15: input is a string, "
        "including empty; normalize case, remove punctuation except apostrophes, then split.\n"
        "Lines 16–19: shuffle the local list, join it, capitalize and print.\n"
        "Lines 22–25: interactive I/O is only under the main guard.\n"
        f"Command: {' '.join(['python3', *args])}",
        flush=True,
    )
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(PROJECT))
    import Speak_Like_yoda

    measure(Speak_Like_yoda)
