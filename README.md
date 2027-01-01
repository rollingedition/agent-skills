# Rolling Edition agent skills

You learned a method from a book. Your coding agent should follow the same one. Each skill here is one of Rolling Edition's books in the Agent Skills format: the book's procedures, step by step, each step linked to the section it comes from, with the chapters as references and the examples as scripts.

Every skill is built from its book's current edition, whose examples ran at pinned versions, and it's rebuilt with every new edition. When a library changes, the book and its skill change together.

This repository is generated from the books, so changes made here are overwritten. To correct a skill, open a pull request on its book's repository: the procedures are its `skill.md`.

## The skills

| Book | Skill | Edition | Examples |
| --- | --- | --- | --- |
| [Agent Harnesses](https://rollingedition.com/agent-harnesses) | `agent-harnesses` | 2026.12.29 | 68 of 68 examples pass |
| [Business Intelligence with Agents](https://rollingedition.com/business-intelligence-with-agents) | `business-intelligence-with-agents` | 2026.12.24 | 87 of 87 examples pass |
| [Causal Inference for Data Scientists](https://rollingedition.com/causal-inference-for-data-scientists) | `causal-inference-for-data-scientists` | 2026.12.5 | 58 of 58 examples pass |
| [Context Engineering](https://rollingedition.com/context-engineering) | `context-engineering` | 2026.12.5 | 57 of 57 examples pass |
| [Data Governance as Code](https://rollingedition.com/data-governance-as-code) | `data-governance-as-code` | 2026.12.13 | 112 of 112 examples pass |
| [Data Pipelines](https://rollingedition.com/data-pipelines) | `data-pipelines` | 2027.01.1 | 56 of 56 examples pass |
| [Document Parsing and Extraction](https://rollingedition.com/document-parsing-and-extraction) | `document-parsing-and-extraction` | 2027.01.1 | 58 of 58 examples pass |
| [Evaluating LLM Applications](https://rollingedition.com/evaluating-llm-applications) | `evaluating-llm-applications` | 2027.01.1 | 58 of 58 examples pass |
| [Experimentation and A/B Testing](https://rollingedition.com/experimentation-and-ab-testing) | `experimentation-and-ab-testing` | 2027.01.1 | 55 of 55 examples pass |
| [Language Models from the Ground Up](https://rollingedition.com/language-models-from-the-ground-up) | `language-models-from-the-ground-up` | 2027.01.1 | 100 of 100 examples pass |
| [Machine Learning with Tabular Data](https://rollingedition.com/machine-learning-with-tabular-data) | `machine-learning-with-tabular-data` | 2026.12.10 | 65 of 65 examples pass |
| [Model Context Protocol in Practice](https://rollingedition.com/model-context-protocol-in-practice) | `model-context-protocol-in-practice` | 2026.12.32 | 72 of 72 examples pass |
| [Observability for LLM Applications](https://rollingedition.com/observability-for-llm-applications) | `observability-for-llm-applications` | 2027.01.1 | 80 of 80 examples pass |
| [Open Table Formats](https://rollingedition.com/open-table-formats) | `open-table-formats` | 2026.12.12 | 45 of 45 examples pass |
| [A Primer on Search Relevance](https://rollingedition.com/primer-on-search-relevance) | `primer-on-search-relevance` | 2026.12.12 | 141 of 141 examples pass |
| [Securing LLM Applications and Agents](https://rollingedition.com/securing-llm-applications-and-agents) | `securing-llm-applications-and-agents` | 2026.12.19 | 60 of 60 examples pass |
| [Small Open Models](https://rollingedition.com/small-open-models) | `small-open-models` | 2026.12.22 | 42 of 42 examples pass |
| [Time Series Forecasting](https://rollingedition.com/time-series-forecasting) | `time-series-forecasting` | 2026.12.17 | 57 of 57 examples pass |
| [Upgrading Python Dependencies](https://rollingedition.com/upgrading-python-dependencies) | `upgrading-python-dependencies` | 2027.01.2 | 63 of 63 examples pass |
| [Vector Search](https://rollingedition.com/vector-search) | `vector-search` | 2027.01.1 | 63 of 63 examples pass |

## Install

**Claude Code:** add the catalog once, then one book, or every book with the MCP server:

```sh
/plugin marketplace add rollingedition/agent-skills
/plugin install agent-harnesses@rolling-edition
/plugin install rolling-edition@rolling-edition
```

A new edition is a new version of its plugin. `claude plugin update agent-harnesses@rolling-edition` fetches it, or turn on auto-update for this catalog in `/plugin`.

**Claude (chat and Cowork):** in Customize, Plugins, add this repository as a marketplace, and install `rolling-edition`.

**Other agents** (Codex, Cursor, GitHub Copilot and more), with the [skills](https://skills.sh) CLI:

```sh
npx skills add rollingedition/agent-skills --skill agent-harnesses
```

Or from rollingedition.ai, which lists every skill for the same command:

```sh
npx skills add https://rollingedition.ai
```

Each book's page on [rollingedition.ai](https://rollingedition.ai/) also has its skill as a zip.

## Licence

[CC BY-NC 4.0](LICENSE), as the books' text is, with our added permission: [Reuse our books](https://rollingedition.com/policies/reuse). Each book's scripts are its code examples, under MIT. The tutoring procedure is adapted from Jane Street's socratic-tutor skill, under MIT. Each skill's `LICENSE.md` gives the credit to use, the scripts' notice and Jane Street's.

## Trademarks

Rolling Edition, its logo and the edition stamp are trademarks of Distributed LLC. The licences cover our books' words and code, not our name or marks. You may say your work is based on a Rolling Edition book, but you may not use our name, logo or stamp to suggest that your work is ours, we endorse it, or verified it.
