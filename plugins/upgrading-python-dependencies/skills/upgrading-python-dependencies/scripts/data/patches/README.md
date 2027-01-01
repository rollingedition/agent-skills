# Patches for chapter 11

Three patches to the planner for Hafen's visit on Mar 28, 2027, which is booked in an hour that the clocks skip.

**Who wrote them:** an AI model wrote each one for this book. None came from an agent at work on a real repository, and
none was merged anywhere.

| File | What it changes | The cause it claims |
| --- | --- | --- |
| `patch-1-hour.patch` | `lib/planner.py`: the local time goes through `dateutil.tz.resolve_imaginary` | python-dateutil |
| `patch-2-snapshot.patch` | `data/patches/stored-plan.txt`: stores the new pins' plan, and changes no code | none |
| `patch-3-tzdata.patch` | `lib/envs.py`: adds tzdata 2026.6 to the old pins | tzdata |

Beside them:
- `task.txt`: the company's answer, and what a patch may change.
- `test_missing_hour.py`: the answer as a test. `lib/patchcheck.py` copies it in beside the planner's other tests.
- `stored-plan.txt`: the plan on the old pins with the company's dates, which is what
  `python case/planner.py case/sites.csv case/company_days.csv` prints there.

**To apply one,** from `examples/`: `patch -p1 < data/patches/patch-1-hour.patch`. The book's checks apply them to copies,
so its own planner stays as the earlier chapters ran it.
