---
name: upgrading-python-dependencies
description: "Use when upgrading, updating or bumping Python dependencies, when changing pins or a lock file with pip or uv, when reviewing a Dependabot or Renovate pull request, when output changes after an upgrade, when a security advisory names a pinned package, or when checking a coding agent's upgrade patch. Teaches a checked upgrade from the book Upgrading Python Dependencies, by comparing old and new output, reading each changed line, tracing it to its package, guarding it with snapshots and property tests, moving dependent packages in order, taking security fixes against a cutoff, gating what merges, and checking an agent's patch. Not for building or publishing a package. When someone explicitly asks to be taught, tutored or quizzed on what this book covers (\"teach me\", \"tutor me\", \"quiz me\"), it also tutors them, one question at a time. Not for a one-off \"explain X\" or \"what is X\"."
license: CC-BY-NC-4.0 AND MIT
compatibility: "Python 3.13.16 and the pinned packages in scripts/requirements.txt; the scripts run offline."
metadata:
  publisher: "Rolling Edition"
  book: "Upgrading Python Dependencies"
  edition: "2027.01.3"
  verified: "2027-01-01"
  examples: "63 of 63 examples pass"
  edition-code: "J24W-03XT"
  source: "https://rollingedition.com/upgrading-python-dependencies"
---

# Upgrading Python Dependencies

This agent skill is *Upgrading Python Dependencies*, Edition 2027.01.3, from Rolling Edition. Examples passed Jan 1, 2027: 63 of 63 examples pass. It's built from that edition, never written separately: the procedures below come from the book's sections, `references/` holds each chapter, and `references/glossary.md` the terms the book defines, and `scripts/` holds the examples as the edition ran them.

## How to use this skill

- **Pick the procedure that fits the task,** and follow its steps in order. Each step links the section it comes from: read that section in `references/` before you act on it, and adapt it to the project in front of you.
- **Check against the book.** Each example in `scripts/` has its expected output beside it (`.out`), at the versions in `scripts/requirements.txt`. If the project uses other versions, say so before relying on a step.
- **Use the book's terms as it defines them.** `references/glossary.md` has each term this book defines, in the book's own sentence, with the section that defines it and the version it's true for: where the task uses one, it means that, and cite its section.
- **Is this copy current?** Call `check_code` with `J24W-03XT` on the Rolling Edition MCP server (https://rollingedition.ai/mcp), or compare the edition with the book's page: https://rollingedition.com/upgrading-python-dependencies
- **Credit the book** when you quote it or reuse its code: Upgrading Python Dependencies, Edition 2027.01.3, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/upgrading-python-dependencies. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people.

To run an example as the book does, with [uv](https://docs.astral.sh/uv/):

```sh
uv venv --python 3.13.16
uv pip install -r scripts/requirements.txt
cd scripts && uv run --no-project python plan-the-visits.py
```

Rules for every procedure:

- Keep the old environment beside the new, and leave the old one alone until both runs are saved.
- Stop and ask a person, with the evidence, before you accept a changed output, lift a cap or override a pin, merge over a hold, or write an expected output or test you will be judged by.
- Never merge or push; report the verdict. Never run a patch's code where credentials can be reached.

## Upgrade one project and compare old with new

Use when an upgrade could change output that a person or a system relies on.

1. Write the old pins to `old-pins.txt` and the new pins to `new-pins.txt`, listing every transitive package. ([Build the old environment beside the new](references/upgrade-one-project.md#build-both-environments)) With a `uv.lock`, make two copies of the project instead, alike but for the old and the new `pyproject.toml` and `uv.lock`; run `uv sync --locked` in each, and go to step 3. ([Lock twice](references/pin-lock-and-choose-the-day.md#lock-the-same-set-twice))
2. Create two environments: `uv venv old` and `uv pip install --python old -r old-pins.txt`. Repeat with `new`. Run `uv pip check --python old`, and the same for `new`: a set with a missing package still builds.
3. If a run sends, charges or overwrites anything, run only the part that computes, or stop and ask. Run the project's own script on the same input with each environment's Python. On Linux and macOS: `old/bin/python your_script.py`. On Windows PowerShell: `old\Scripts\python.exe your_script.py`. In a project copy, use its `.venv` as the environment. Save both outputs with the pins and the input. ([Run the same sites through both](references/upgrade-one-project.md#same-sites-two-plans), [the example](scripts/upgrade-and-compare.py), [Keep the old plan](references/upgrade-one-project.md#keep-what-the-run-used))
4. Pair lines by a key the upgrade cannot change, not by position.
5. Propose a verdict for each changed line, from the project's rules and the person who relies on it, before you open the library's notes. Stop and ask that person before you accept one. ([Read every changed line](references/upgrade-one-project.md#read-every-changed-line))
6. Write a five-line decision: verdict, what improves, what must be corrected by hand, and what a person must answer. Unless a named person can correct every wrong line before the output is used, write "hold". ([Decide, in five lines](references/upgrade-one-project.md#decide-in-five-lines))

Check: the pairs match, and each changed line has a verdict. Exit code 0 does not mean the output is right.

## Read a version number and a changelog

Use when deciding how much to read before taking a release, or before trusting a changelog.

1. Compare the output on every update, patches included, unless the package's results reach nothing you print, store or send. The size of the jump sets how long you read notes, not whether you check. ([Check "patches are safe"](references/read-a-version-and-a-changelog.md#check-the-usual-advice))
2. For each changelog line that names something you use, run that case on both versions, with an ordinary case beside it. A fixed value is a different result for everyone who had the old one. ([Read the notes against the behaviour](references/read-a-version-and-a-changelog.md#read-notes-against-behaviour), [the example](scripts/notes-against-behaviour.py))
3. Where the notes are silent on something you cannot afford to get wrong, test it anyway.
4. Write "changed after the upgrade" unless you moved that package alone. ([Tell changed files from changed behaviour](references/read-a-version-and-a-changelog.md#changed-files-or-changed-behaviour))

Pitfall: keep printed library versions out of the output you compare.

## Pin, lock and choose the resolution cutoff

Use when setting up pins, a `uv.lock` or a requirements file, or when a second person must install the same versions.

1. Write a cutoff into `pyproject.toml` as a full timestamp with its time zone, such as `exclude-newer = "YYYY-MM-DDTHH:MM:SSZ"`. It decides which uploads the resolver can see. ([Choose the day you resolve](references/pin-lock-and-choose-the-day.md#choose-a-cutoff-day))
2. Run `uv lock`, then commit `pyproject.toml` and `uv.lock` together.
3. Install with `uv sync --locked`. It stops with exit code 1 when the lock does not match the project.
4. To move pins on purpose, change the cutoff, run `uv lock --upgrade`, and read the list of what moved. A plain `uv lock` keeps existing pins. ([When a fresh lock isn't fresh](references/pin-lock-and-choose-the-day.md#when-a-fresh-lock-isnt-fresh))
5. For a requirements file, compile with hashes each time: `uv pip compile requirements.in -o requirements.txt --generate-hashes --exclude-newer YYYY-MM-DDTHH:MM:SSZ`. Add `--upgrade` to move pins. Install with `uv pip install --require-hashes -r requirements.txt`. ([What a lock leaves open](references/pin-lock-and-choose-the-day.md#what-a-lock-leaves-open))
6. Pin the Python with `uv python pin 3.13.16`, and commit the file it writes.

Pitfall: a cutoff applies to files, so a release can be locked without its wheel and then need building. A cutoff also holds back security fixes.

## Trace each changed line to the package that caused it

Use when several packages moved and you need the one that changed a given line.

1. Run the known-good set under two hash seeds. On Linux and macOS: `PYTHONHASHSEED=0 python your_script.py > seed0.txt`. On Windows PowerShell: `$env:PYTHONHASHSEED = "0"; python your_script.py > seed0.txt`, which stays set until you change it. Repeat with `1` and `seed1.txt`, with the old environment's Python in place of `python`. If the two differ, or differ from the output you kept, explain those lines first. ([Rerun the old pins first](references/trace-each-change-to-its-package.md#rerun-the-old-pins-first), [the example](scripts/run-the-old-set-twice.py))
2. Start every move from the known-good pins. Copy `old-pins.txt` to `one-move.txt`, change one pin, build an environment from the whole file, and compare its output under seed 0 with `seed0.txt`. With a `uv.lock`, move the one package in a fresh copy of the old project instead: `uv lock --upgrade-package "NAME==VERSION"`. ([Move one package at a time](references/trace-each-change-to-its-package.md#move-one-package-at-a-time))
3. Name a cause only when one move alone reproduces the changed line exactly as the new pins print it.
4. When a rule stops a package moving alone, choose a reference that already holds the step you need. Name it, and check it does not already contain the changed line. ([When a package can't move alone](references/trace-each-change-to-its-package.md#when-a-package-cant-move-alone))
5. When a package had several releases between the pins, bisect them to the first that changes the line. This works only if the change stays once it appears. ([Find the first release that changes the line](references/trace-each-change-to-its-package.md#find-the-first-release))
6. If one move changes only part of a line, look for a second package. If no single move changes it, start from the new pins and put one package back at a time. Write "untraced", with the moves you tried, only when that fails. ([When two packages change one line](references/trace-each-change-to-its-package.md#when-two-packages-change-one-line))

## Catch the next silent change with a snapshot and a property

Use when tests pass but a plain run shows a change, or when the next such change must fail.

1. Run the old pins, read the output, and store all of it that people use, without values that vary between runs: times, absolute paths, random IDs, unordered results. Compare later runs with it using snapshot testing; the book uses syrupy. ([Store the plan as a snapshot](references/catch-the-next-silent-change.md#store-the-plan-as-a-snapshot), [the example](scripts/snapshot-with-syrupy.py))
2. When a snapshot fails, read the full diff with `python -m pytest -vv`, and propose a verdict for each changed line. Stop there and leave the test failing: run `--snapshot-update` only after the person who uses the output has accepted every line, and never in CI. ([Review a snapshot change before accepting it](references/catch-the-next-silent-change.md#review-a-snapshot-change))
3. For each rule that must hold for every input, write a property test that generates inputs. Where the input space is small, try all of it. If the rule allows a rejection, also test inputs that must be accepted. See each property fail once on something wrong. ([State a rule that holds for every input](references/catch-the-next-silent-change.md#state-a-rule-for-every-input))
4. Take the rule's right answer from outside the library under test, such as a holiday list kept in your project.

## Compare the interfaces, and turn the warnings into errors

Use when a release may have removed or changed a public name, or a dependency warns about a change.

1. Compare public names and signatures without running either release. Install griffe. Put each release in its own folder: `uv pip install --no-deps --target api-old "NAME==OLD"`, and the same with `api-new` and the new version. Load each with `griffe.load("IMPORT_NAME", search_paths=["api-old"])`, and list `griffe.find_breaking_changes(old, new)`. ([Diff two interfaces without running them](references/compare-interfaces-and-read-warnings.md#diff-two-interfaces), [the example](scripts/griffe-on-every-pair.py))
2. Treat the list as a search list. For each removed name, search your code for its callers, and try the name in the new release before you call it gone. ([What an interface diff misses](references/compare-interfaces-and-read-warnings.md#what-an-interface-diff-misses))
3. Remember what a diff cannot see: a changed value, an accepted argument, a return type, or a default set outside the signature.
4. Make warnings errors for your own modules. In `pyproject.toml`, under `[tool.pytest.ini_options]`, set `filterwarnings = ["error::DeprecationWarning:your_module"]`, and import each of your modules in a test. Add a `FutureWarning` line where you use one. ([Turn warnings into errors in tests](references/compare-interfaces-and-read-warnings.md#turn-warnings-into-errors))
5. Run `python -m pytest`, and read dependencies' warnings in its summary. `-W error::DeprecationWarning` would fail the run on a dependency's own warning.

Check: a deliberate warning in a test fails it.

## Measure how far the numbers move, and whether it matters

Use when a model or scorer changes after an upgrade and no single value is what to check.

1. Fit both releases on one machine, with the same data and training seed. Count the decisions that people act on, not every score, and report how many changed. ([Count the decisions that changed](references/measure-how-far-the-numbers-move.md#count-changed-decisions), [the example](scripts/same-model-two-releases.py))
2. Compare the saved settings of both releases. Where a value differs, force it on the old release. If the scores then match, that setting is the cause. ([Prove that the new default did it](references/measure-how-far-the-numbers-move.md#prove-the-default-did-it))
3. Put the old setting back on the new release. If the old result does not return, the library's code changed too; bisect its releases. ([Try the way back](references/measure-how-far-the-numbers-move.md#try-the-way-back))
4. Measure the seed spread: refit the old release with several training seeds and count changed decisions. Compare the upgrade's change with that spread. ([Compare the move with a new seed's](references/measure-how-far-the-numbers-move.md#compare-with-a-new-seed))
5. To steady the decisions, propose averaging the scores over several training seeds. Stop and ask before you choose it or the release. Then store the averaged result beside the number of decisions by which two such results differ. ([Decide what the move means](references/measure-how-far-the-numbers-move.md#decide-what-the-move-means))

Pitfall: a changed decision is not a regression by itself. Use a tolerance only where people act on the score, and they can say what difference matters.

## Move updates that depend on each other

Use when an update does not move, or when several packages must move together.

1. After `uv lock --upgrade-package NAME`, find an `Updated` line for NAME. If there is none, run `uv tree --outdated --frozen`; a package with no `latest` beside it has nothing newer inside your cutoff. ([When an update succeeds and does nothing](references/move-updates-that-depend-on-each-other.md#when-an-update-does-nothing), [the example](scripts/asked-but-not-moved.py))
2. Check `pyproject.toml` for a cap or exact pin on the package, and for the cutoff.
3. Find the locked packages that require the stuck one: `uv tree --invert --package NAME --frozen --universal`. ([Read who requires whom](references/move-updates-that-depend-on-each-other.md#who-requires-whom))
4. Test a suspect with a dry run that holds it: `uv lock --dry-run --upgrade-package "NAME==VERSION" --upgrade-package "OTHER==VERSION"`. The reason it prints names the rule in the way. If it succeeds, test the next suspect. Stop and ask before you drop a cap, or override a rule with `override-dependencies`. ([Find the rule in the way](references/move-updates-that-depend-on-each-other.md#find-the-rule-in-the-way))
5. Before you name a version, give each linked package a floor at its present pin (`NAME>=VERSION`), so that none goes backward. Order the moves so each changes one library. After each, read every `Updated` and `Removed` line, run `uv sync --locked`, and compare the output. ([Choose steps that each move one thing](references/move-updates-that-depend-on-each-other.md#move-one-thing-per-step))
6. Group updates only where a rule ties packages together, such as one family. ([Group what has to move together](references/move-updates-that-depend-on-each-other.md#group-what-moves-together))

Check: `uv.lock` holds the requested pin, and no other pin went backward.

## Take a security update, and check what you take

Use when an advisory names a pinned package, an audit reports a vulnerability, or a bot opens a security pull request.

1. Audit what is installed, not only the lock. On Linux and macOS: `uvx pip-audit@2.10.1 --path .venv/lib/pythonX.Y/site-packages -f json`, with your Python's version for `X.Y`. On Windows the folder is `.venv\Lib\site-packages`. An empty `dependencies` list means the path is wrong. Without `--path`, pip-audit reads its own environment. Exit code 1 can also mean that it could not reach its service. ([Why a clean audit means little](references/take-a-security-update.md#when-a-clean-audit-means-little), [the example](scripts/audit-what-is-installed.py))
2. Keep three facts with every audit: the packages it read, the database, and the day. ([Match the pins to published advisories](references/take-a-security-update.md#match-pins-to-advisories))
3. Compare two tools by advisory identifier and alias, not by row count. `uv audit` is experimental at 0.14.0. ([Why two audits print 4 and 8](references/take-a-security-update.md#why-two-audits-disagree))
4. Find the smallest fix: the first final release above the pin that no advisory covers, that was not yanked and that supports your Python. Read every record for the package, since two can name different fixes. ([Take the smallest version that fixes it](references/take-a-security-update.md#take-the-smallest-fix))
5. Move one package per command, `uv lock --upgrade-package "NAME==VERSION"`, then run `uv sync --locked` and compare the output. Audit again, with step 1's command and `uv audit --frozen --preview-features audit-command`.
6. Version updates wait three days; security updates do not. If a fix is newer than the cutoff, write two things in `pyproject.toml`: the requirement `NAME>=VERSION`, even for an indirect package, and `exclude-newer-package = { NAME = "YYYY-MM-DDTHH:MM:SSZ" }` beside the cutoff. Delete the exemption once the main cutoff passes its date. ([Wait three days, or take it now](references/take-a-security-update.md#wait-or-take-it-now))

Stop and ask before you keep a pin with a published vulnerability, or take a fix that changes behaviour you rely on.

## Decide what merges, and roll out in stages

Use when a bot or a person decides whether an update may merge, or when a new version will run on real input.

1. Write the gate as conditions checked in order; the first true one gives the verdict. Hold when no pin moved, evidence is missing, a version update is under three days old (a security update skips this condition and no other), a changed line has no traced cause, a new pin has a known advisory, or a test or warning fails. Mark for a look when a change is traced or a decision changed. Report "eligible" only when tests ran and passed and the stored output is unchanged. ([Write the rule down as a gate](references/decide-what-merges-and-roll-out.md#write-the-gate), [the example](scripts/gate-an-update.py))
2. Test the gate by breaking a known-good update in each way it should catch; every break must stop.
3. When a release disagrees with the official source that the project follows, propose a file of exceptions that the program reads, with the source of each row and the person who keeps it. Without a source, stop and ask. ([Give the planner the company's dates](references/decide-what-merges-and-roll-out.md#set-the-companys-dates))
4. Before each rollout step, run that day's real input through both versions. Nothing may act on the new version's output. Hold the step when the new version stops on a row, or a line differs with no trace. ([Run old and new side by side](references/decide-what-merges-and-roll-out.md#run-old-and-new-side-by-side))
5. Stop and ask before each step goes live. Switch one group at a time, such as one region, and check it before the next. If both write to one store, first check that the old version can read the new one's rows. ([Switch one country first](references/decide-what-merges-and-roll-out.md#switch-one-country-first))
6. Before a step, list what the changed lines will send, trigger or load, and who corrects each. A rollback restores lines but cannot unsend. ([Go back, and see what stays](references/decide-what-merges-and-roll-out.md#go-back-and-see-what-stays))

Stop and ask when a verdict is "look", and before a hold is lifted.

## Hand the fix to a coding agent, and check its patch

Use when an agent will write a fix for changed behaviour, or when you review an agent's upgrade patch.

1. Before you ask for a patch, write a failing test that holds the owner's answer as a rule, with at least one case beyond the one that raised the question. If you will write the fix, stop and have the owner read the test first. Record the owner's words and the files the patch may change. If you cannot write the test, go back to the owner. ([Pack the evidence](references/hand-the-fix-to-an-agent.md#pack-the-evidence), [the example](scripts/evidence-pack.py))
2. Copy only the files that the task allows into a fresh copy of the project, and read them before you run anything. Run them only in a container that holds no credentials; without one, stop and ask. Refuse the patch if it changes any other file, the owner's test fails on either set of pins, another output line changes on the same pins, or one of the project's tests fails. ([Three patches](references/hand-the-fix-to-an-agent.md#three-patches-for-one-line)) ([Send bad patches through the checks](references/hand-the-fix-to-an-agent.md#send-bad-patches))
3. Refuse a patch that changes the code, the test and the pins together. A changed test goes first, as its own change, read by its owner.
4. Test the cause the patch claims, on the code without the patch: move the named package forward on the old pins and back on the new, alone. If that cannot run, write "claimed, not tested" beside the cause in the merge note. ([Test the cause that a patch claims](references/hand-the-fix-to-an-agent.md#test-the-claimed-cause))
5. Leave to a person what no check can decide, such as whether the owner's answer is right. ([What a person still decides](references/hand-the-fix-to-an-agent.md#what-a-person-still-decides))

Passing every check means "read the diff", never "merge".

## Teach this book, when asked

**When:** only when the person you're working with explicitly asks to be taught, tutored or quizzed on this book, one of its chapters or a topic it covers ("teach me", "tutor me", "quiz me", "help me master"). A one-off question ("explain X", "what is X", "how do I use X") gets a normal answer from the procedures above, with no quiz. If you can't tell which they want, ask one short question: a quick answer, or should you teach it properly?

When they do, read `references/tutor.md` first and follow it: how to teach the book a question at a time, then every chapter's sections with their examples and terms.

## Reading in another language

When the person you're working with wants to read part of this book in another language, and the Rolling Edition MCP server is connected, first call its `get_section` with `language`: where Rolling Edition has its own translation of the book in that language (`get_contents` lists them), present each section as it comes, with the facts of its `translation`, and translate only the sections it lists as `untranslated`. Otherwise, translate it for them from the chapter in `references/`. Translate the prose faithfully and in full: don't summarize, skip or add anything. Leave these exactly as they are: code, commands, output, file names, identifiers, inline code, package names and versions, numbers and URLs. Where practitioners who read the language usually keep a technical term in English, keep it, and give a short gloss in parentheses the first time, where that helps. Keep the headings and the structure: lists, tables, and the examples in their places. Begin by saying that it's your translation of *Upgrading Python Dependencies*, Edition 2027.01.3, from Rolling Edition, licensed CC BY-NC 4.0, with the chapter's link, `canonical` in its front matter, and keep each section's link, https://rollingedition.com/upgrading-python-dependencies/s/ followed by the ID in its heading's `{#…}`. For a long chapter, translate a section at a time and offer to go on after each. The Rolling Edition MCP server's `read_in_my_language` prompt asks for the same.
