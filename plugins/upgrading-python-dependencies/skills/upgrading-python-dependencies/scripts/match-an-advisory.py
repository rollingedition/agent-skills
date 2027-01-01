"""Match the two old pins to the frozen advisory records, as an audit does: a record covers a version when one of its
ranges does. Each advisory comes as two records, one from the GitHub Advisory Database (GHSA) and one from the PyPA
(PYSEC), and they can disagree. For CVE-2022-40896 the GHSA record says 2.15.0 fixed it and the PYSEC record says
2.15.1. The point rests on the counts and the two fixed versions printed below."""
from lib import checks, index
import json

from lib.uvrun import DATA

records = [json.loads(path.read_text(encoding="utf-8")) for path in sorted((DATA / "advisories").glob("*.json"))]
PINS = {"idna": "3.3", "pygments": "2.7.4"}


def fixed_in(rec: dict, name: str) -> str:
    """The version a record's ECOSYSTEM range fixes, for the package `name`. GIT ranges give commits, not versions."""
    for affected in rec["affected"]:
        if index.norm(affected["package"]["name"]) == index.norm(name):
            for rng in affected["ranges"]:
                for event in rng["events"] if rng["type"] == "ECOSYSTEM" else []:
                    if "fixed" in event:
                        return event["fixed"]
    raise ValueError(f"{rec['id']} fixes nothing for {name}")


for name, pin in PINS.items():
    matched = checks.advisory_matches(records, name, pin)
    cves = {alias for rid in matched for alias in next(r for r in records if r["id"] == rid)["aliases"]
            if alias.startswith("CVE-")}
    print(f"{name} {pin}, records matched:", len(matched))
    print(f"{name} {pin}, advisories behind them (CVE ids):", len(cves))
    for rid in matched:
        print(f"{name} {pin}, {rid} fixed in:", fixed_in(next(r for r in records if r["id"] == rid), name))

ghsa = next(r for r in records if r["id"] == "GHSA-mrwq-x4v8-fh7p")
pysec = next(r for r in records if r["id"] == "PYSEC-2023-117")
print("CVE-2022-40896, GHSA record fixed in:", fixed_in(ghsa, "pygments"))
print("CVE-2022-40896, PYSEC record fixed in:", fixed_in(pysec, "pygments"))
