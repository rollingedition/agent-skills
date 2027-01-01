"""Make the helper's deprecation warning fail a pytest run and leave other modules' warnings alone: three places for the
filter, on cachetools 7.3.3, then the repaired helper under the same setting on both releases. The test file does
nothing but import the helper and call it once."""
import tempfile
from pathlib import Path

import lib  # first: fixes threads and seeds
from lib import envs, pytests

TEST = "import holiday_check\n\n\ndef test_it_counts():\n    assert holiday_check.holidays_uncached('IN', 'MH', 2027)\n"
SETTING = '[tool.pytest.ini_options]\nfilterwarnings = ["error::DeprecationWarning:holiday_check"]\n'
CALL = 'import warnings\n\nwarnings.filterwarnings("error", category=DeprecationWarning, module="holiday_check")\n'
FLAG = ["-W", "error::DeprecationWarning:holiday_check"]

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    pythons = {envs.PINS[name]["cachetools"]: envs.build_env(name, envs.PINS[name], root) for name in ("old", "o-cache")}
    for python in pythons.values():
        envs.lend_runtime(python, ["pytest"])

    def run(label: str, version: str, files: dict, flags: list, repaired: bool = False) -> None:
        """One pytest run in a fresh copy of the project, which holds FILES as well as the test."""
        project = pytests.copy_examples(root / label.replace(" ", "-"))
        for name, text in {"case/test_helper.py": TEST, **files}.items():
            (project / name).write_text(text, encoding="utf-8")
        helper = project / "case" / "holiday_check.py"
        if repaired:                                # without the decorator and its import, nothing else changed
            text = helper.read_text(encoding="utf-8")
            for line in ("from cachetools import cached\n", "@cached(cache=None)\n"):
                text = text.replace(line, "")
            helper.write_text(text, encoding="utf-8")
        done = pytests.run_pytest(pythons[version], project, ["-q", *flags, "case/test_helper.py"])
        print(f"exit code, {label}: {done.returncode}")

    run("no filter", "7.3.3", {}, [])
    run("call in conftest.py", "7.3.3", {"conftest.py": CALL}, [])
    run("setting in pyproject.toml", "7.3.3", {"pyproject.toml": SETTING}, [])
    run("flag on the command line", "7.3.3", {}, FLAG)
    run("repaired helper with the setting, cachetools 7.3.3", "7.3.3", {"pyproject.toml": SETTING}, [], repaired=True)
    run("repaired helper with the setting, cachetools 8.0.0", "8.0.0", {"pyproject.toml": SETTING}, [], repaired=True)
