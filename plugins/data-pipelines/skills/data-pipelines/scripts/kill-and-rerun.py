"""Kill a dbt build ten times, each time after a marker shows that its slow model has started. The table the last good build
left stays whole every time, and the rerun gives back the same digest. The printed line that the prose rests on is the
last one: the rerun's digest equals the good build's in all ten trials."""
from lib import runtime

work = runtime.apply(runtime.scratch("kill-and-rerun"))

from pathlib import Path  # noqa: E402

from lib import recover  # noqa: E402

TRIALS = 10


def yes(flag):
    """A yes or no as a word, so that a printed line reads as a fact and not as a value."""
    return "yes" if flag else "no"


marker = Path(work) / "marker.csv"  # written by the model's pre-hook when the build reaches it
built = recover.build_nights(work, ["2026-11-29"], extra={"marker": str(marker), "width": recover.WIDTH}, slow=True)
assert built["2026-11-29"][0], built["2026-11-29"][2]  # the good build
good = recover.slow_digest(work)
print("digest of the table from the good build:", good)

rerun_equal = 0
for trial in range(1, TRIALS + 1):
    marker.unlink(missing_ok=True)
    proc = recover.start_build(work, marker)  # a child process: killing it must not kill this script
    running = recover.wait_for_marker(proc, marker)
    proc.kill()  # SIGKILL: no cleanup runs
    proc.wait()
    intact = recover.slow_digest(work) == good  # the table the good build left
    ok, _, error = recover.rerun(work, marker)
    again = recover.slow_digest(work) == good
    assert running and intact and ok, error  # a build killed after its start leaves the old table, and reruns clean
    rerun_equal += again
    print(f"trial {trial:2d}: running when killed: {yes(running)}; old table whole: {yes(intact)}; rerun ok: {yes(ok)}; "
          f"rerun digest equal: {yes(again)}")
print(f"trials with the rerun's digest equal to the good build's: {rerun_equal} of {TRIALS}")
assert rerun_equal == TRIALS
