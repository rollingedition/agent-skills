"""griffe's breaking changes for each of the eight pairs of releases the book ships, read from their wheels without
importing any of them. A count is griffe's breakages for one pair, by kind. It counts changes to public names, not
calls that would fail, so a long list can still leave the plan unchanged, and a short one can change it. The planner's
changed lines sit beside the counts for the four pairs the planner can run alone from the old pins."""
from lib import griffepairs  # first: fixes threads and seeds

PAIRS = [  # (old wheel, new wheel, label, the planner's environment for the new release alone or None)
    ("python_dateutil-2.9.0.post0-py2.py3-none-any.whl", "python_dateutil-3.0.0-py2.py3-none-any.whl",
     "dateutil 2.9.0.post0 to 3.0.0", None),
    ("python_dateutil-2.9.0.post0-py2.py3-none-any.whl", "python_dateutil-4.0.0-py3-none-any.whl",
     "dateutil 2.9.0.post0 to 4.0.0", None),
    ("python_dateutil-3.0.0-py2.py3-none-any.whl", "python_dateutil-4.0.0-py3-none-any.whl",
     "dateutil 3.0.0 to 4.0.0", None),
    ("holidays-0.109-py3-none-any.whl", "holidays-0.111-py3-none-any.whl", "holidays 0.109 to 0.111", "h111"),
    ("phonenumbers-9.0.45-py2.py3-none-any.whl", "phonenumbers-9.0.46-py2.py3-none-any.whl",
     "phonenumbers 9.0.45 to 9.0.46", "o-phone"),
    ("sqlglot-30.31.0-py3-none-any.whl", "sqlglot-30.36.0-py3-none-any.whl", "sqlglot 30.31.0 to 30.36.0",
     "o-sqlglot-36"),
    ("cachetools-7.3.3-py3-none-any.whl", "cachetools-8.0.0-py3-none-any.whl", "cachetools 7.3.3 to 8.0.0",
     "o-cache"),
    ("xgboost_cpu-3.4.1-py3-none-manylinux_2_28_x86_64.whl", "xgboost_cpu-3.5.0-py3-none-manylinux_2_28_x86_64.whl",
     "xgboost-cpu 3.4.1 to 3.5.0", None),
]

if __name__ == "__main__":
    found = griffepairs.measure(PAIRS)
    changes = griffepairs.plan_changes(PAIRS)
    griffepairs.show(PAIRS, found, changes)
    griffepairs.draw(PAIRS, found, changes)
