# Sample lock and requirements for chapter 9

The three files here describe one project with two old pins: `idna==3.3` and `pygments==2.7.4`. They are samples for
the reader to read, and no update tool treats them as a project, because their names end in `.sample`.

- `old-pins.pyproject.sample`: the project's two requirements.
- `old-pins.uv.lock.sample`: `uv lock` (uv 0.14.0) run on 2026-12-31 against pypi.org, so the lock records PyPI's
  URLs and PyPI's hashes. Its hashes are PyPI's, unchanged.
- `old-pins.requirements.sample`: `uv export --format requirements-txt` from that lock, with its hashes.

The examples do not re-resolve these files: they copy the lock into a scratch project and audit it against the frozen
advisories. Licence: CC BY 4.0 for the sample's text. The two pinned releases carry their own licence files: idna 3.3 is BSD
3-Clause (`idna-3.3.dist-info/LICENSE.md`), and pygments 2.7.4 is the BSD licence in `Pygments-2.7.4.dist-info/LICENSE`
(read on 2026-12-31 from the two wheels, which are not shipped here).
