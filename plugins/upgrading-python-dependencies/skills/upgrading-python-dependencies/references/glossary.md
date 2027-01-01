---
title: "Glossary"
book: "Upgrading Python Dependencies"
edition: "2027.01.3"
canonical: "https://rollingedition.com/upgrading-python-dependencies/glossary"
---

# Glossary of *Upgrading Python Dependencies*

The 49 terms this book defines, as Edition 2027.01.3 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/upgrading-python-dependencies/glossary

## advisory

An advisory is a published record of a known vulnerability in a package.

- Also: security advisory
- Defined in: [Match the pins to published advisories](take-a-security-update.md#match-pins-to-advisories)
- Address: https://rollingedition.com/concepts/dependency-management/advisory

## affected range

An affected range is the set of versions that an advisory lists as vulnerable.

- Part of: advisory
- Defined in: [Match the pins to published advisories](take-a-security-update.md#match-pins-to-advisories)
- Address: https://rollingedition.com/concepts/dependency-management/affected-range

## attestation

An attestation is a signed statement about a file, such as which workflow built or published it. Anyone who downloads the file can check the signature, to confirm who made the statement and that it's about exactly that file.

- Defined in: [Check where a file came from](take-a-security-update.md#check-where-a-file-came-from)
- Address: https://rollingedition.com/concepts/dependency-management/attestation

## backtracking

Backtracking is a resolver's way of searching: when a choice breaks a rule, it goes back to an earlier choice and tries another release there.

- Part of: resolver
- Defined in: [Build a small resolver](pin-lock-and-choose-the-day.md#a-small-resolver)
- Address: https://rollingedition.com/concepts/dependency-management/backtracking

## behaviour change

A behaviour change is a change in a package that leaves a call working but makes it give a different result for the same input. It can break code that relied on the old result, without raising an error.

- Also: behavior change
- Defined in: [Read the notes against the behaviour](read-a-version-and-a-changelog.md#read-notes-against-behaviour)
- Address: https://rollingedition.com/concepts/dependency-management/behaviour-change

## breaking change

A breaking change is a change in a package that can stop code written for an earlier release from working, such as a removed function or a new required argument.

- Also: backward-incompatible change
- Contrasts with: behaviour change
- Defined in: [Check "patches are safe" against 334 releases](read-a-version-and-a-changelog.md#check-the-usual-advice)
- Address: https://rollingedition.com/concepts/dependency-management/breaking-change

## calendar versioning

Calendar versioning is a scheme in which the version number is built from the release date, often with a counter. It doesn't try to say whether a release breaks anything.

- Also: CalVer
- Defined in: [Take a version number apart](read-a-version-and-a-changelog.md#take-a-version-apart)
- Address: https://rollingedition.com/concepts/dependency-management/calendar-versioning

## changelog

A changelog is a project's own written list of what changed in each release.

- Also: change log
- Defined in: [Read the notes against the behaviour](read-a-version-and-a-changelog.md#read-notes-against-behaviour)
- Address: https://rollingedition.com/concepts/dependency-management/changelog

## CVE number

A CVE number is a public identifier for one known vulnerability, given out by the CVE Program so that every database and tool can refer to the same flaw.

- Also: CVE ID, CVE identifier
- Defined in: [Match the pins to published advisories](take-a-security-update.md#match-pins-to-advisories)
- Address: https://rollingedition.com/concepts/dependency-management/cve-number

## dependency

A dependency is a separately released package that a project, or another package, needs in order to work.

- Also: dependencies
- Defined in: [A small planner and its six pins](upgrade-one-project.md#the-planner-and-its-pins)
- Address: https://rollingedition.com/concepts/dependency-management/dependency

## dependency audit

A dependency audit is a check of a project's package versions against a database of advisories, to find the versions with known vulnerabilities.

- True for: pip-audit 2.10.1
- Computed from: advisory
- Implemented by: pip-audit 2.10.1
- Defined in: [Match the pins to published advisories](take-a-security-update.md#match-pins-to-advisories)
- Address: https://rollingedition.com/concepts/dependency-management/dependency-audit

## deprecation warning

A deprecation warning is a message, raised when code uses a feature that still works, to say that the feature is discouraged and likely to be removed in a later release.

- Also: DeprecationWarning
- Contrasts with: breaking change
- Defined in: [Who hears a deprecation warning](compare-interfaces-and-read-warnings.md#who-hears-a-warning)
- Address: https://rollingedition.com/concepts/dependency-management/deprecation-warning

## differential test

A differential test is a test that gives the same inputs to two versions or implementations of a program and reports where their results differ.

- Also: differential testing
- Defined in: [Compare two releases on inputs you made up](catch-the-next-silent-change.md#compare-two-releases-on-made-inputs)
- Address: https://rollingedition.com/concepts/dependency-management/differential-test

## direct dependency

A direct dependency is a package that a project lists among its own requirements.

- A kind of: dependency
- Defined in: [Build a small resolver](pin-lock-and-choose-the-day.md#a-small-resolver)
- Address: https://rollingedition.com/concepts/dependency-management/direct-dependency

## file hash

A file hash is a short fingerprint computed from a file's bytes, which changes when the bytes do. An installer with the expected hash can reject a downloaded file that doesn't match it.

- Also: hash digest
- Defined in: [Lock twice, get the same bytes](pin-lock-and-choose-the-day.md#lock-the-same-set-twice)
- Address: https://rollingedition.com/concepts/dependency-management/file-hash

## floor

A floor, or lower bound, is the oldest release of a package that a project accepts, written into its requirements so that a resolver can't go back past it.

- Also: lower bound
- Part of: version specifier
- Defined in: [Choose steps that each move one thing](move-updates-that-depend-on-each-other.md#move-one-thing-per-step)
- Address: https://rollingedition.com/concepts/dependency-management/floor

## interface diff

An interface diff is a list of what was added, removed or changed between the public interfaces of two releases of a package.

- Also: API diff
- True for: griffe 2.5.0
- Computed from: public interface
- Implemented by: griffe 2.5.0
- Defined in: [Diff two interfaces without running them](compare-interfaces-and-read-warnings.md#diff-two-interfaces)
- Address: https://rollingedition.com/concepts/dependency-management/interface-diff

## known-good set

A known-good set is a set of package versions that has been tested together and found to work, kept as the point to compare with or go back to.

- Defined in: [Rerun the old pins first](trace-each-change-to-its-package.md#rerun-the-old-pins-first)
- Address: https://rollingedition.com/concepts/dependency-management/known-good-set

## lock file

A lock file is a generated file that records the exact version of every package a project needs, transitive dependencies included, usually with a hash of each file. Machines with the same platform and Python version that install from it get the same versions.

- Also: lockfile
- Defined in: [Lock twice, get the same bytes](pin-lock-and-choose-the-day.md#lock-the-same-set-twice)
- Address: https://rollingedition.com/concepts/dependency-management/lock-file

## one-hot split

A one-hot split is a decision-tree split on a categorical column that separates one category from all the others.

- Contrasts with: partition split
- Defined in: [Prove that the new default did it](measure-how-far-the-numbers-move.md#prove-the-default-did-it)
- Address: https://rollingedition.com/concepts/dependency-management/one-hot-split

## output snapshot

An output snapshot is a stored copy of a program's output that a test compares with a new run, so that a change in the output makes the test fail, unless the test allows for it.

- Also: golden file
- True for: syrupy 8.0.2
- Implemented by: syrupy 8.0.2
- Defined in: [Store the plan as a snapshot](catch-the-next-silent-change.md#store-the-plan-as-a-snapshot)
- Address: https://rollingedition.com/concepts/dependency-management/output-snapshot

## package index

A package index is a server that lists the releases of many packages and offers their files to installers; PyPI is the public one for Python.

- Defined in: [A small planner and its six pins](upgrade-one-project.md#the-planner-and-its-pins)
- Address: https://rollingedition.com/concepts/dependency-management/package-index

## partition split

A partition split is a decision-tree split on a categorical column that divides the categories into two groups of any size.

- Also: partition-based split
- Defined in: [Prove that the new default did it](measure-how-far-the-numbers-move.md#prove-the-default-did-it)
- Address: https://rollingedition.com/concepts/dependency-management/partition-split

## pin

A pin is a rule that allows exactly one version of a package.

- Also: version pin
- Close to: https://rollingedition.com/concepts/artificial-intelligence/pinned-revision
- Defined in: [A small planner and its six pins](upgrade-one-project.md#the-planner-and-its-pins)
- Address: https://rollingedition.com/concepts/dependency-management/pin

## pre-release

A pre-release is a version published for testing ahead of a final release, such as an alpha, a beta or a release candidate. It sorts before that final release, and installers normally skip it.

- Also: prerelease
- A kind of: release
- Defined in: [Take a version number apart](read-a-version-and-a-changelog.md#take-a-version-apart)
- Address: https://rollingedition.com/concepts/dependency-management/pre-release

## prediction churn

Prediction churn is the share of inputs that get a different prediction from two versions of a model, whichever version is right.

- Defined in: [Count the decisions that changed](measure-how-far-the-numbers-move.md#count-changed-decisions)
- Address: https://rollingedition.com/concepts/dependency-management/prediction-churn

## property test

A property test is a test that states a rule every result must obey and checks it on many generated inputs, where an ordinary test checks one input against one expected answer.

- Also: property-based test, property-based testing
- True for: hypothesis 6.179.0
- Implemented by: hypothesis 6.179.0
- Defined in: [State a rule that holds for every input](catch-the-next-silent-change.md#state-a-rule-for-every-input)
- Address: https://rollingedition.com/concepts/dependency-management/property-test

## public interface

A public interface is the set of names in a package, with their signatures, that its maintainers offer for others to use. Anything outside it is internal, and may change without notice.

- Also: public API
- Defined in: [Diff two interfaces without running them](compare-interfaces-and-read-warnings.md#diff-two-interfaces)
- Address: https://rollingedition.com/concepts/dependency-management/public-interface

## release

A release is one version of a package, published as one or more files that others can install.

- Defined in: [A small planner and its six pins](upgrade-one-project.md#the-planner-and-its-pins)
- Address: https://rollingedition.com/concepts/dependency-management/release

## release bisection

Release bisection is a binary search through a package's releases for the first one that shows a change.

- Also: bisection
- Defined in: [Find the first release that changes the line](trace-each-change-to-its-package.md#find-the-first-release)
- Address: https://rollingedition.com/concepts/dependency-management/release-bisection

## resolution cutoff

A resolution cutoff is a date and time given to a resolver, which then considers only files uploaded to the package index before it. It lets someone repeat a resolve later without picking up newer releases.

- Also: exclude-newer, uploaded-prior-to
- Defined in: [Choose the day you resolve](pin-lock-and-choose-the-day.md#choose-a-cutoff-day)
- Address: https://rollingedition.com/concepts/dependency-management/resolution-cutoff

## resolver

A resolver is the part of a package installer that picks one release of each package, so that every version rule stated by the project and by the packages themselves holds at once.

- Also: dependency resolver
- True for: uv 0.14.0
- Implemented by: uv 0.14.0
- Defined in: [Build a small resolver](pin-lock-and-choose-the-day.md#a-small-resolver)
- Address: https://rollingedition.com/concepts/dependency-management/resolver

## rollback

A rollback is a return to the version that was in use before a change, made when the new one turns out to be wrong.

- Defined in: [Go back, and see what stays](decide-what-merges-and-roll-out.md#go-back-and-see-what-stays)
- Address: https://rollingedition.com/concepts/dependency-management/rollback

## security update

A security update is an update taken to remove a known vulnerability, by moving a package to a version that isn't affected by it.

- Defined in: [Wait three days, or take it now](take-a-security-update.md#wait-or-take-it-now)
- Address: https://rollingedition.com/concepts/dependency-management/security-update

## semantic versioning

Semantic versioning is a scheme that numbers releases in three parts, major, minor and patch: a new major number announces an incompatible change, a new minor number a compatible addition, and a new patch number only compatible fixes. The promise starts at 1.0.0: before it, any release may break code.

- Also: SemVer
- Contrasts with: calendar versioning
- Defined in: [Take a version number apart](read-a-version-and-a-changelog.md#take-a-version-apart)
- Address: https://rollingedition.com/concepts/dependency-management/semantic-versioning

## shadow run

A shadow run is a run of a new version on the same real input as the version in use, with its output compared with that version's and never acted on.

- Also: shadow deployment
- Contrasts with: staged rollout
- Defined in: [Run old and new side by side on today's sites](decide-what-merges-and-roll-out.md#run-old-and-new-side-by-side)
- Address: https://rollingedition.com/concepts/dependency-management/shadow-run

## shrinking

Shrinking is the step in which a property-testing tool replaces a failing input with simpler ones that still fail, until it finds nothing simpler.

- Also: shrink
- Part of: property test
- Defined in: [State a rule that holds for every input](catch-the-next-silent-change.md#state-a-rule-for-every-input)
- Address: https://rollingedition.com/concepts/dependency-management/shrinking

## silent no-op

A silent no-op is a command that reports success, changes nothing and doesn't say so.

- Defined in: [When an update succeeds and does nothing](move-updates-that-depend-on-each-other.md#when-an-update-does-nothing)
- Address: https://rollingedition.com/concepts/dependency-management/silent-no-op

## source distribution

A source distribution, or sdist, is a package file that holds a release's source, which has to be built before it can be installed.

- Also: sdist
- Defined in: [Lock twice, get the same bytes](pin-lock-and-choose-the-day.md#lock-the-same-set-twice)
- Address: https://rollingedition.com/concepts/dependency-management/source-distribution

## staged rollout

A staged rollout is a way to release a new version to one group of users at a time, with a check before each next group.

- Also: phased rollout
- Defined in: [Switch one country first](decide-what-merges-and-roll-out.md#switch-one-country-first)
- Address: https://rollingedition.com/concepts/dependency-management/staged-rollout

## tolerance

A tolerance is the largest difference at which two numbers still count as equal, so that a comparison can pass over differences too small to matter.

- Also: numerical tolerance
- Close to: https://rollingedition.com/concepts/llm-evaluation/comparison-tolerance
- Defined in: [Count the decisions that changed](measure-how-far-the-numbers-move.md#count-changed-decisions)
- Address: https://rollingedition.com/concepts/dependency-management/tolerance

## training seed

A training seed is the number that starts the random choices made while a model is fitted, such as which part of the data each step uses. With the same data, settings, software and hardware, the same seed usually repeats the fit.

- Defined in: [Compare the move with a new seed's](measure-how-far-the-numbers-move.md#compare-with-a-new-seed)
- Address: https://rollingedition.com/concepts/dependency-management/training-seed

## transitive dependency

A transitive dependency is a package that a project doesn't list, and needs only because one of its dependencies requires it.

- Also: indirect dependency
- A kind of: dependency
- Defined in: [Build a small resolver](pin-lock-and-choose-the-day.md#a-small-resolver)
- Address: https://rollingedition.com/concepts/dependency-management/transitive-dependency

## update group

An update group is a set of dependency updates put into one pull request, instead of one pull request for each.

- Also: grouped updates
- Defined in: [Group what has to move together](move-updates-that-depend-on-each-other.md#group-what-moves-together)
- Address: https://rollingedition.com/concepts/dependency-management/update-group

## upgrade

An upgrade is the move of a dependency from the release that a project uses to a newer one.

- Also: dependency upgrade
- Defined in: [Build the old environment beside the new](upgrade-one-project.md#build-both-environments)
- Address: https://rollingedition.com/concepts/dependency-management/upgrade

## version specifier

A version specifier is the part of a requirement that says which versions of a package are allowed, written as one or more comparisons, such as >=2.9,<4.

- Also: version constraint
- Defined in: [Take a version number apart](read-a-version-and-a-changelog.md#take-a-version-apart)
- Address: https://rollingedition.com/concepts/dependency-management/version-specifier

## virtual environment

A virtual environment is a folder that points to one Python and holds the packages installed for it, apart from those of every other project on the machine.

- Also: venv
- Defined in: [Build the old environment beside the new](upgrade-one-project.md#build-both-environments)
- Address: https://rollingedition.com/concepts/dependency-management/virtual-environment

## waiting period

A waiting period is a set number of days between a release's upload and the first day that you accept it. It gives other people time to find a problem first.

- Also: cooldown, minimum release age
- Defined in: [Wait three days, or take it now](take-a-security-update.md#wait-or-take-it-now)
- Address: https://rollingedition.com/concepts/dependency-management/waiting-period

## wheel

A wheel is a Python package file that's ready to install: an installer unpacks it, with no build step.

- Also: .whl
- Contrasts with: source distribution
- Defined in: [Lock twice, get the same bytes](pin-lock-and-choose-the-day.md#lock-the-same-set-twice)
- Address: https://rollingedition.com/concepts/dependency-management/wheel
