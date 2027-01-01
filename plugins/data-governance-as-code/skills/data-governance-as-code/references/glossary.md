---
title: "Glossary"
book: "Data Governance as Code"
edition: "2027.01.1"
canonical: "https://rollingedition.com/data-governance-as-code/glossary"
---

# Glossary of *Data Governance as Code*

The 151 terms this book defines, as Edition 2027.01.1 has them, each in the book's own sentence. When a task this skill covers uses one, it means what it says here: read its section before you rely on it, and cite the section. Where a definition depends on a package, it says the version this edition pins and runs its examples on. On the web: https://rollingedition.com/data-governance-as-code/glossary

## access log

An access log is a record of who read or changed which data, and when, often including refused requests. It is used to investigate misuse and to find out who has looked at one person's data.

- Contrasts with: audit log
- Defined in: [Keep values out of the record](audit-and-evidence.md#keep-values-out-of-the-record)
- Address: https://rollingedition.com/concepts/data-governance/access-log

## access review

An access review is a regular check of who can reach which data or systems, compared with what each person needs or uses. Its purpose is to find access that's no longer justified and remove it.

- Also: access reviews
- Computed from: audit log
- Computed from: policy
- Defined in: [Audit and evidence](audit-and-evidence.md)
- Address: https://rollingedition.com/concepts/data-governance/access-review

## approximate threshold

In locality-sensitive hashing, a fast way to find near-duplicates, the approximate threshold is an estimate of the similarity above which two items are likely to be flagged as a possible match. With each item summarized as b bands of r hash values, it's (1/b)^(1/r).

- Formula: `(1/b)^(1/r)`
- Computed from: locality-sensitive hashing
- Defined in: [Tune LSH for recall, then confirm every pair](governing-data-for-ai.md#tune-lsh-then-confirm)
- Address: https://rollingedition.com/concepts/data-engineering/approximate-threshold

## AssertCurrentSchemaId

AssertCurrentSchemaId, in the REST catalog API of the Apache Iceberg table format, is a condition that a writer can attach to a commit on a table: the commit succeeds only if the table's current schema ID is the one named. It stops a writer from relying on a schema that has since changed.

- Part of: https://rollingedition.com/concepts/data-engineering/commit
- Defined in: [Report what a schema change reaches](governance-in-ci.md#report-what-a-schema-change-reaches)
- Address: https://rollingedition.com/concepts/data-warehousing/assert-current-schema-id

## attribute

An attribute, in access control, is a fact about the person asking, the data or the request, such as a department, a sensitivity label or the time of day. Policy rules grant or deny access by testing attributes.

- Also: attributes
- Comes before: attribute-based access control
- Defined in: [Access policies as code](access-policies-as-code.md)
- Address: https://rollingedition.com/concepts/data-governance/attribute

## attribute-based access control

Attribute-based access control grants or denies each request by testing facts about it: who is asking, what data they want, what they want to do with it and, sometimes, circumstances such as the time. A person's role is one such fact among others.

- Also: ABAC
- Defined in: [Narrow by attribute: region, consent and purpose](access-policies-as-code.md#narrow-by-attribute)
- Address: https://rollingedition.com/concepts/data-governance/attribute-based-access-control

## audit log

An audit log is a record of who did what in a system, when, and with what outcome, kept so that someone can check it later.

- Also: audit logs
- Defined in: [Audit and evidence](audit-and-evidence.md)
- Address: https://rollingedition.com/concepts/data-governance/audit-log

## branch protection

Branch protection is a setting on a code host such as GitHub that restricts how an important branch can change. It can require passing checks and approved reviews before a merge, and block direct or forced pushes.

- Comes before: gate
- Defined in: [Gate the pull request, not the commit](governance-in-ci.md#gate-the-pull-request)
- Address: https://rollingedition.com/concepts/data-engineering/branch-protection

## breaking-change checker

A breaking-change checker is a tool that compares two versions of a schema and reports the changes that would break the programs that read it, such as a removed column.

- Also: breaking-change checkers
- Defined in: [Governance in CI](governance-in-ci.md)
- Address: https://rollingedition.com/concepts/data-governance/breaking-change-checker

## candidate pair

A candidate pair is two items that a fast, approximate method has flagged as possibly similar, so that only such pairs, and not every pair in the collection, go on to an exact comparison.

- Also: candidate pairs
- Part of: locality-sensitive hashing
- Defined in: [Tune LSH for recall, then confirm every pair](governing-data-for-ai.md#tune-lsh-then-confirm)
- Address: https://rollingedition.com/concepts/data-engineering/candidate-pair

## catalog

A catalog is the registry of a data platform's tables: their names, schemas and locations, and often their owners and descriptions. Query engines use it to find tables, and people use it to see what data exists.

- Defined in: [Catalog a table with its owner and classifications](governance-end-to-end.md#catalog-a-table)
- Address: https://rollingedition.com/concepts/data-governance/catalog

## catalog label

A catalog label, in Apache Iceberg's REST catalog specification, is a piece of metadata, such as an owner or a classification, that a catalog attaches to a table, view or column and returns along with it. It comes from the catalog, not from the table's own metadata, and a client may ignore it.

- Also: labels
- Contrasts with: table property
- A kind of: metadata
- Part of: https://rollingedition.com/concepts/data-engineering/rest-catalog
- Defined in: [Write descriptions into the table's schema](a-catalog-you-can-test.md#write-descriptions-into-the-schema)
- Address: https://rollingedition.com/concepts/data-warehousing/catalog-label

## Cedar schema

A Cedar schema is a file that declares the types of users, actions and resources that policies in Cedar, an access-control language, may refer to, with their attributes. Cedar can check a set of policies against it.

- Comes before: policy validation
- Defined in: [Write the same rules in Cedar](access-policies-as-code.md#the-same-rules-in-cedar)
- Address: https://rollingedition.com/concepts/data-governance/cedar-schema

## chance of a candidate

The chance of a candidate, in locality-sensitive hashing, is the probability that two items are picked for an exact comparison, given how similar they are. A good setting makes it high for similar pairs and low for the rest.

- Formula: `P(candidate) = 1 − (1 − sʳ)ᵇ`
- Measured from: candidate pair
- Defined in: [Tune LSH for recall, then confirm every pair](governing-data-for-ai.md#tune-lsh-then-confirm)
- Address: https://rollingedition.com/concepts/data-engineering/candidate-probability

## checkout

A checkout is a copy of a repository's files at one branch or commit, placed in a folder where you can read, run or change them. Two checkouts side by side let a tool compare two versions.

- Also: checkouts
- Defined in: [Governance in CI](governance-in-ci.md)
- Address: https://rollingedition.com/concepts/data-engineering/checkout

## classification

A data classification is a label that says how sensitive a table or column is, usually on an ordered scale such as public, internal, confidential and restricted. Who may see the data, and how it must be protected, depend on it.

- Also: classifications
- Part of: metadata
- Defined in: [Keep the metadata in a reviewed file](a-catalog-you-can-test.md#keep-metadata-in-a-reviewed-file)
- Address: https://rollingedition.com/concepts/data-governance/classification

## code owner

A code owner is a person or team named as responsible for certain files in a repository, usually in a file called CODEOWNERS. Code hosts such as GitHub request their review automatically when a pull request changes those files.

- Also: code owners, CODEOWNERS
- Contrasts with: owner rule
- Computed from: metadata
- Defined in: [Route each domain's reviews by path](governance-in-ci.md#a-folder-and-a-code-owner-per-domain)
- Address: https://rollingedition.com/concepts/data-engineering/code-owner

## column lineage

Column lineage is a record of which input columns each column of an output table was made from. Lineage between whole tables says only that one feeds another, while column lineage shows which outputs a sensitive column fed, as far as the steps were recorded.

- Contrasts with: run event
- A kind of: lineage
- Defined in: [Trace each output column to its sources](lineage-from-pipelines.md#trace-output-columns)
- Address: https://rollingedition.com/concepts/data-pipelines/column-lineage

## column mask

A column mask is an access rule that replaces or hides a column's values for people who aren't allowed to see them, such as showing only the last four digits of a card number. The stored data doesn't change.

- Also: column masks
- Part of: decision document
- Defined in: [Access policies as code](access-policies-as-code.md)
- Address: https://rollingedition.com/concepts/data-governance/column-mask

## columnLineage facet

The columnLineage facet is a block of metadata in OpenLineage, an open standard for recording where data comes from. Attached to a job's output dataset, it lists which input columns each output column was made from.

- A kind of: facet
- Computed from: column lineage
- Defined in: [Trace each output column to its sources](lineage-from-pipelines.md#trace-output-columns)
- Address: https://rollingedition.com/concepts/data-pipelines/column-lineage-facet

## complete mediation

Complete mediation is the security principle that every access to every object must be checked for permission, whatever route it takes. A check in one tool protects nothing that another tool can reach without it.

- Defined in: [Hand the same policies to an engine that enforces them](enforcing-policies-on-queries.md#engine-enforcement)
- Address: https://rollingedition.com/concepts/data-governance/complete-mediation

## consent

Consent, in data governance, is a person's agreement to one use of their data, such as marketing email, which they can withdraw. A system records it so that each use can check who said yes and hasn't withdrawn it.

- A kind of: attribute
- Contrasts with: erasure
- Contrasts with: retention
- Defined in: [Retention, consent and erasure](retention-consent-erasure.md)
- Address: https://rollingedition.com/concepts/data-governance/consent

## copy-on-write

Copy-on-write is a way for a table format to apply deletes and updates: the writer makes a new copy, with the change made, of every data file that holds an affected row. Writes cost more, and reads stay fast because nothing has to be merged.

- Contrasts with: merge-on-read
- The same as: https://rollingedition.com/concepts/data-engineering/copy-on-write
- Defined in: [Delete expired rows with row deletes](retention-consent-erasure.md#delete-expired-rows)
- Address: https://rollingedition.com/concepts/data-warehousing/copy-on-write

## coverage

In this book, coverage is the share of the labelled pieces of personal data in a body of text that lie wholly inside what a detector found, even where it gave them the wrong label. That is the share that masking the detections would hide completely.

- Measured from: truth
- Defined in: [Measure a detector against labelled spans](finding-personal-data.md#measure-against-labelled-spans)
- Address: https://rollingedition.com/concepts/data-governance/coverage

## coverage check

In this book, the coverage check is an automated check of a data catalog against the file that describes its tables. It flags any table with no owner, and any column with no classification or with one less strict than its name suggests.

- A kind of: gate
- Computed from: metadata
- Computed from: scratch platform
- Defined in: [Fail the pull request that adds an unclassified column](governance-end-to-end.md#fail-the-pull-request)
- Address: https://rollingedition.com/concepts/data-governance/coverage-check

## CRM

A CRM, or customer relationship management system, is the application in which a company keeps its records of customers, such as contact details, purchases and conversations. Sales, marketing and support teams use it, and much of what it holds is personal data.

- Defined in: [Read consent where the query runs](retention-consent-erasure.md#consent-at-query-time)
- Address: https://rollingedition.com/concepts/data-engineering/crm

## Croissant

Croissant is a format, published by MLCommons, for describing machine-learning datasets so that software can read the description. It has set fields for what a dataset holds, who made it, its licence and its files.

- True for: mlcroissant 1.1.1
- Implemented by: mlcroissant 1.1.1
- Defined in: [Generate the dataset card from the run](governing-data-for-ai.md#generate-the-dataset-card)
- Address: https://rollingedition.com/concepts/data-governance/croissant

## cross-check

In this book, the cross-check compares the database's own query log with the audit log, in both directions: it looks for queries that ran with no audit record, and for records of allowed queries that the database's log doesn't show.

- Also: cross-check against the query log
- True for: duckdb 2.0.1
- Computed from: rewritten digest
- Computed from: engine query log
- Defined in: [Cross-check the log against DuckDB's query log](audit-and-evidence.md#cross-check-the-query-log)
- Address: https://rollingedition.com/concepts/data-governance/cross-check

## data document

A data document, in Open Policy Agent (OPA), is the information that policies can read besides the request itself, such as who belongs to which group. It's loaded ahead of time, while the request arrives as the input.

- Contrasts with: input
- Computed from: metadata
- Defined in: [Generate the data the policy reads](access-policies-as-code.md#generate-the-data-the-policy-reads)
- Address: https://rollingedition.com/concepts/data-governance/data-document

## dataset

A dataset, in data lineage, is any separate body of data that a job can read or write, such as a table or a file. It's identified by a name together with a namespace, which says what system the name belongs to.

- Also: datasets
- Comes before: job
- Defined in: [Send a run event from every pipeline](lineage-from-pipelines.md#send-run-events)
- Address: https://rollingedition.com/concepts/data-pipelines/dataset

## dataset card

A dataset card is a document kept with a dataset that says what's in it, where it came from and what was done to it. It's for whoever trains a model on the data, or audits one.

- Also: dataset cards
- Computed from: run
- Defined in: [Generate the dataset card from the run](governing-data-for-ai.md#generate-the-dataset-card)
- Address: https://rollingedition.com/concepts/data-governance/dataset-card

## decision

A decision, in access control, is the answer that a policy engine returns for one request: allow or deny, sometimes with conditions such as columns to mask. The code that asked for it has to enforce it.

- Also: decisions
- Computed from: policy
- Computed from: input
- Computed from: data document
- Comes before: enforcement layer
- Part of: decision record
- Defined in: [Access policies as code](access-policies-as-code.md)
- Address: https://rollingedition.com/concepts/data-governance/decision

## decision document

In this book, a decision document is the structured answer that a policy engine returns for one request: not only allow or deny, but details such as which rows to filter, which columns to mask and why.

- A kind of: decision
- Defined in: [Return the decision as one document](access-policies-as-code.md#return-the-decision-as-one-document)
- Address: https://rollingedition.com/concepts/data-governance/decision-document

## decision record

A decision record, in access control, is an audit log entry for one request to use data: who asked, for what data, whether it was allowed and which rules decided. It lets someone check later why the request was granted or refused.

- Also: decision records
- Part of: audit log
- Defined in: [Audit and evidence](audit-and-evidence.md)
- Address: https://rollingedition.com/concepts/data-governance/decision-record

## decision table

A decision table is a table that lists each combination of conditions in a row, with the action or result that applies to it. It puts a set of rules in one place, so that gaps and contradictions stand out.

- Also: who-sees-what table
- Contrasts with: policy test
- Defined in: [Check who sees what from a decision table](access-policies-as-code.md#check-who-sees-what)
- Address: https://rollingedition.com/concepts/data-governance/decision-table

## deny by default

Deny by default is an access rule under which every request is refused unless another rule explicitly allows it. Anything new or forgotten, such as a table added later, starts closed unless a rule is broad enough to cover it.

- Also: default deny
- A kind of: fail-safe defaults
- Part of: policy
- Defined in: [Deny by default, then allow by role](access-policies-as-code.md#deny-by-default-then-allow-by-role)
- Address: https://rollingedition.com/concepts/data-governance/deny-by-default

## deny list

A deny list is a list of values that a system must catch or refuse. In detecting personal data, it's a list of known words, such as staff names, that the detector flags wherever they appear.

- Also: deny lists
- True for: presidio-analyzer 2.2.366
- Contrasts with: PII model
- Defined in: [Replace personal data in the text, then measure what's left](governing-data-for-ai.md#replace-personal-data)
- Address: https://rollingedition.com/concepts/data-governance/deny-list

## deploy

A deploy is the step that puts a reviewed change into effect on a running system, such as applying new table definitions, settings and permissions to a data platform. It is usually automated, so that each one happens the same way.

- Comes before: scratch platform
- Defined in: [Governance in CI](governance-in-ci.md)
- Address: https://rollingedition.com/concepts/data-governance/deploy

## deprecated

Deprecated describes a field, table or feature that still works but is no longer recommended, usually because something has replaced it or it will be removed. In a data contract, it is a flag that warns the people who use the data.

- Comes before: deprecation rule
- Defined in: [Deprecate a column before removing it](governance-in-ci.md#deprecate-before-removing)
- Address: https://rollingedition.com/concepts/data-governance/odcs-deprecated

## deprecation rule

In this book, the deprecation rule says that a column may be removed from a table only after the main branch has marked it deprecated, so that its users get a warning first.

- A kind of: gate
- Contrasts with: breaking-change checker
- Defined in: [Deprecate a column before removing it](governance-in-ci.md#deprecate-before-removing)
- Address: https://rollingedition.com/concepts/data-governance/deprecation-rule

## differencing

Differencing is an attack on published totals. Someone subtracts the answers for two groups that differ by one person or a few, such as a whole team and the team without one member, and learns the value for those left out, though neither answer shows it.

- Contrasts with: minimum group size
- Defined in: [Hold back small groups in reports](enforcing-policies-on-queries.md#hold-back-small-groups)
- Address: https://rollingedition.com/concepts/data-governance/differencing

## DIRECT

DIRECT, in the OpenLineage standard for recording where data comes from, marks an input column whose values go into an output column, by being copied, transformed or aggregated.

- Also: DIRECT input
- Contrasts with: INDIRECT
- Defined in: [Add the inputs that decide which rows exist](lineage-from-pipelines.md#add-indirect-inputs)
- Address: https://rollingedition.com/concepts/data-pipelines/direct-input

## doc

In an Apache Iceberg schema, doc is an optional text comment on a column that says what it holds. It's stored in the table's metadata, so every engine that reads the table can see it.

- True for: pyiceberg 0.12.0
- Part of: catalog
- Contrasts with: classification
- Defined in: [Write descriptions into the table's schema](a-catalog-you-can-test.md#write-descriptions-into-the-schema)
- Address: https://rollingedition.com/concepts/data-warehousing/doc

## domain

A domain, in data governance, is an area of the business, such as sales or finance, that a group of tables belongs to. It groups related data, while the owner is the team answerable for it.

- Part of: metadata
- Comes before: domain rule
- Defined in: [Keep the metadata in a reviewed file](a-catalog-you-can-test.md#keep-metadata-in-a-reviewed-file)
- Address: https://rollingedition.com/concepts/data-governance/domain

## domain rule

A domain rule is a data policy that one business domain, such as sales or finance, writes and owns for its own tables. It applies on top of the rules that hold for the whole organization.

- Also: domain rules
- Contrasts with: global rule
- Part of: federated computational governance
- Defined in: [Layer domain rules on the global rules](governance-in-ci.md#run-global-and-domain-rules)
- Address: https://rollingedition.com/concepts/data-governance/domain-rule

## effective false positive

An effective false positive is a warning from an automated code check that its user chooses not to act on, even if it's technically correct. The team behind Tricorder, Google's code-analysis platform, uses the term to judge its checks from the developer's side.

- Comes before: noise
- Defined in: [Count waived findings per check](governance-in-ci.md#count-waived-findings)
- Address: https://rollingedition.com/concepts/data-governance/effective-false-positive

## enforcement layer

In this book, an enforcement layer is the part of a data platform that applies access decisions. It carries out the policy's answer on each query, by denying the query, filtering its rows or masking its columns.

- Defined in: [Enforcing policies on queries](enforcing-policies-on-queries.md)
- Address: https://rollingedition.com/concepts/data-governance/enforcement-layer

## engine query log

An engine query log is a database engine's own record of the queries it ran, often with their times. Because the engine writes it, it can also show queries that didn't pass through your application.

- Also: query log, DuckDB's query log
- True for: duckdb 2.0.1
- Contrasts with: audit log
- Defined in: [Cross-check the log against DuckDB's query log](audit-and-evidence.md#cross-check-the-query-log)
- Address: https://rollingedition.com/concepts/data-governance/engine-query-log

## equality delete

An equality delete, in Apache Iceberg, marks rows as deleted by their column values, such as every row with a given order ID, instead of by file and position. The writer doesn't have to find the rows first, but later reads have to compare rows with those values.

- Also: equality deletes
- Contrasts with: position delete
- Part of: merge-on-read
- A kind of: https://rollingedition.com/concepts/data-engineering/delete-file
- Defined in: [Delete expired rows with row deletes](retention-consent-erasure.md#delete-expired-rows)
- Address: https://rollingedition.com/concepts/data-warehousing/equality-delete

## erasure

Erasure is removing one person's data from a system, usually at their request. Deleting their rows isn't enough by itself, because copies can remain in tables built from them and in old versions that storage keeps.

- Comes before: erasure register
- Defined in: [Retention, consent and erasure](retention-consent-erasure.md)
- Address: https://rollingedition.com/concepts/data-governance/erasure

## erasure register

In this book, an erasure register is a list of the people whose data has been deleted at their request, each kept only as a code that can't be matched to a person without a secret key. Data loaded again later, from a backup or another system, is checked against it, so that rows that return under the same identifier are found.

- Computed from: HMAC
- Defined in: [An erased learner comes back](retention-consent-erasure.md#erased-learner-comes-back)
- Address: https://rollingedition.com/concepts/data-governance/erasure-register

## erasure scan

In this book, an erasure scan is a check that reads every file in the data warehouse, metadata files included, looking for the IDs and identifying values of a person whose data should have been deleted.

- Part of: erasure
- Defined in: [Prove the erasure by reading every file](retention-consent-erasure.md#verify-the-erasure)
- Address: https://rollingedition.com/concepts/data-governance/erasure-scan

## evidence

In an audit, evidence is any record that shows whether a control, such as a rule about who may see customer data, was in place and working. It can be a log, a report or a signed approval.

- Computed from: audit log
- Computed from: policy
- Computed from: access review
- Computed from: cross-check
- Computed from: hash chain
- Computed from: policy test
- Computed from: decision table
- Defined in: [Audit and evidence](audit-and-evidence.md)
- Address: https://rollingedition.com/concepts/data-governance/evidence

## exact matching

Exact matching is a strict way to score a tool that finds entities in text, such as names or phone numbers: a predicted entity counts as correct only if its start, end and type all match the labelled one. A partly right span is an error.

- Contrasts with: overlap matching
- Measured from: truth
- Defined in: [Measure a detector against labelled spans](finding-personal-data.md#measure-against-labelled-spans)
- Address: https://rollingedition.com/concepts/data-governance/exact-matching

## facet

A facet, in the OpenLineage standard for data lineage, is a block of metadata attached to a run, a job or a dataset, such as a table's schema. Facets let an event say more than which data was read and written.

- Also: facets
- Part of: run event
- Defined in: [Send a run event from every pipeline](lineage-from-pipelines.md#send-run-events)
- Address: https://rollingedition.com/concepts/data-pipelines/facet

## fail-safe defaults

Fail-safe defaults is a security principle: access is refused unless a rule grants it. A missing rule then keeps out someone who should get in, a mistake that gets noticed, instead of letting in someone who shouldn't.

- Defined in: [Deny by default, then allow by role](access-policies-as-code.md#deny-by-default-then-allow-by-role)
- Address: https://rollingedition.com/concepts/data-governance/fail-safe-defaults

## federated computational governance

Federated computational governance is a principle of data mesh, an approach in which each business domain owns the data it produces. The domains and the platform team agree on the rules that hold for all data, each domain's team decides the rest for its own, and software applies the rules automatically.

- Defined in: [Layer domain rules on the global rules](governance-in-ci.md#run-global-and-domain-rules)
- Address: https://rollingedition.com/concepts/data-governance/federated-computational-governance

## field ID

A field ID is a permanent integer that Apache Iceberg gives each column of a table when the column is created. Files are read by ID, not by name or position, so a column can be renamed or moved without rewriting data.

- Also: field IDs
- True for: pyiceberg 0.12.0
- The same as: https://rollingedition.com/concepts/data-engineering/field-id
- Comes before: catalog label
- Defined in: [Key column metadata by field ID](a-catalog-you-can-test.md#key-column-metadata-by-field-id)
- Address: https://rollingedition.com/concepts/data-warehousing/field-id

## finding already on main

In this book, a finding already on main is a problem that an automated check also reports on the main branch, so the change under review didn't cause it.

- Also: findings already on main
- Defined in: [Run every check as one job](governance-in-ci.md#run-every-rule-as-one-job)
- Address: https://rollingedition.com/concepts/data-governance/finding-on-main

## finding ID

A finding ID is a stable name for one problem that a checking tool reports, usually built from the rule and the thing that broke it. It lets the same problem be recognized, tracked or waived from run to run.

- Also: finding IDs
- Comes before: finding already on main
- Comes before: waiver
- Defined in: [Layer domain rules on the global rules](governance-in-ci.md#run-global-and-domain-rules)
- Address: https://rollingedition.com/concepts/data-governance/finding-id

## function with side effects

A function with side effects is one that changes something outside its own result, such as writing to a table or advancing a sequence. A query that only appears to read data can change it by calling one.

- Also: has_side_effects
- Defined in: [Allow only catalog tables, CTEs and subqueries](enforcing-policies-on-queries.md#allow-only-catalog-sources)
- Address: https://rollingedition.com/concepts/data-governance/function-with-side-effects

## gate

A gate is an automated check that a change must pass before it can merge or be released. If the check fails, the change is blocked until someone fixes it or approves an exception.

- Also: gates
- The same as: https://rollingedition.com/concepts/llm-evaluation/gate
- Comes before: finding already on main
- Defined in: [Run every check as one job](governance-in-ci.md#run-every-rule-as-one-job)
- Address: https://rollingedition.com/concepts/data-governance/gate

## global rule

A global rule, in federated data governance, is a policy that applies to every domain's data, such as how personal data must be labelled. The domains and the platform team agree on it, and each domain can add rules of its own.

- Also: global rules
- Part of: federated computational governance
- Defined in: [Layer domain rules on the global rules](governance-in-ci.md#run-global-and-domain-rules)
- Address: https://rollingedition.com/concepts/data-governance/global-rule

## greedy decoding

Greedy decoding is a way of generating text from a language model: at each step it takes the single most likely next token instead of sampling. On one machine, the same prompt then nearly always gives the same output, at the cost of variety.

- The same as: https://rollingedition.com/concepts/large-language-models/greedy-decoding
- Contrasts with: https://rollingedition.com/concepts/large-language-models/sampling
- Defined in: [Draft metadata with a local model](a-catalog-you-can-test.md#draft-descriptions-with-a-local-model)
- Address: https://rollingedition.com/concepts/data-engineering/greedy-decoding

## hash chain

A hash chain is a log in which every record stores a hash, a short fingerprint, of the record before it. Changing or removing an earlier record breaks the link to the next one, so a check finds it, unless whoever made the change also recomputed every hash after it.

- Also: chain
- Part of: audit log
- Defined in: [Chain the records so an edit shows](audit-and-evidence.md#chain-the-records)
- Address: https://rollingedition.com/concepts/data-governance/hash-chain

## head

The head of a hash chain, a log where each record stores the previous record's hash, is the hash of its last record, often kept with the number of records. Written down where the log's writer can't change it, it lets a check find a record up to that point that was edited or removed afterwards, even if the chain has been rebuilt.

- Also: chain head
- Part of: hash chain
- Defined in: [Chain the records so an edit shows](audit-and-evidence.md#chain-the-records)
- Address: https://rollingedition.com/concepts/data-governance/chain-head

## HMAC

HMAC is a way of combining a secret key with a hash function to make a short code for a message. Only someone with the key can make or check the code, so it can show that a message is genuine and unchanged, or serve as a pseudonym that nobody else can compute.

- Defined in: [Keep pseudonyms consistent with a keyed hash](governing-data-for-ai.md#consistent-pseudonyms)
- Address: https://rollingedition.com/concepts/data-engineering/hmac

## IDENTITY edge

An IDENTITY edge is a link between two columns, in a record of where data comes from, that says the output is an unchanged copy of the input. The name comes from OpenLineage, an open standard for such records. A value in the input, such as a person's ID, can therefore be looked up in the copy too.

- Also: IDENTITY edges
- A kind of: DIRECT
- Defined in: [Plan an erasure from lineage](retention-consent-erasure.md#plan-erasure-from-lineage)
- Address: https://rollingedition.com/concepts/data-pipelines/identity-edge

## impact analysis

Impact analysis is working out what a change would affect before it's made, by following everything that depends on the thing being changed, directly or through something else.

- Computed from: lineage graph
- Defined in: [Find what a column change breaks](lineage-from-pipelines.md#impact-of-a-column-change)
- Address: https://rollingedition.com/concepts/data-pipelines/impact-analysis

## implicit flow

Implicit flow is information that passes through a condition instead of being copied. If a program writes something only when a secret value is true, whoever sees what was written learns that value.

- Defined in: [Add the inputs that decide which rows exist](lineage-from-pipelines.md#add-indirect-inputs)
- Address: https://rollingedition.com/concepts/data-governance/implicit-flow

## INDIRECT

INDIRECT, in OpenLineage's column-level lineage, is the label for an input column that affects an output without supplying its value, such as one used to filter, join or sort.

- Also: INDIRECT input
- Contrasts with: DIRECT
- Defined in: [Add the inputs that decide which rows exist](lineage-from-pipelines.md#add-indirect-inputs)
- Address: https://rollingedition.com/concepts/data-pipelines/indirect-input

## input

In Open Policy Agent, input is the JSON document that a service sends with each request for a decision. It usually says who wants to do what, and the policy's rules read its fields.

- Defined in: [Shape the request like Trino's](access-policies-as-code.md#shape-the-request-like-trinos)
- Address: https://rollingedition.com/concepts/data-governance/policy-input

## job

A job, in data lineage, is a process that reads or writes datasets, such as a pipeline that builds one table from others. Lineage links the datasets it reads to the ones it writes.

- Also: jobs
- Defined in: [Send a run event from every pipeline](lineage-from-pipelines.md#send-run-events)
- Address: https://rollingedition.com/concepts/data-pipelines/job

## keyed pseudonym

A keyed pseudonym is a code that replaces an identifier such as a name or a user ID, computed by hashing the identifier with a secret key. Under one key, the same identifier always gets the same code, but nobody without the key can recompute it from a guess.

- Also: keyed pseudonyms
- Computed from: HMAC
- A kind of: pseudonym
- Contrasts with: pseudonymize
- Defined in: [Keep pseudonyms consistent with a keyed hash](governing-data-for-ai.md#consistent-pseudonyms)
- Address: https://rollingedition.com/concepts/data-governance/keyed-pseudonym

## last4

last4 is this book's name for a mask that shows only the last four digits of a card number.

- A kind of: column mask
- Defined in: [Write each mask as SQL in one place](enforcing-policies-on-queries.md#write-masks-as-sql)
- Address: https://rollingedition.com/concepts/data-governance/last4

## lineage

Lineage is the record of how data moves between datasets, such as tables and files: what each was built from, and what is built from it. It shows what a change can break and where sensitive data went, as far as the steps were recorded.

- Contrasts with: catalog
- Defined in: [Lineage from pipelines](lineage-from-pipelines.md)
- Address: https://rollingedition.com/concepts/data-pipelines/lineage

## lineage graph

A lineage graph is a map of how data flows: tables or columns are the nodes, and an arrow joins each source to whatever is computed from it. It shows where a value came from and what a change would affect.

- Computed from: column lineage
- Computed from: run event
- Defined in: [Find what a column change breaks](lineage-from-pipelines.md#impact-of-a-column-change)
- Address: https://rollingedition.com/concepts/data-pipelines/lineage-graph

## locality-sensitive hashing

Locality-sensitive hashing (LSH) is a way to find similar items without comparing every pair: it uses hash functions that tend to put similar items in the same bucket, so that only items that share a bucket need comparing. It's often used to find near-duplicate documents.

- Also: LSH
- True for: datasketch 2.1.0
- Computed from: MinHash signature
- Implemented by: datasketch 2.1.0
- Defined in: [Tune LSH for recall, then confirm every pair](governing-data-for-ai.md#tune-lsh-then-confirm)
- Address: https://rollingedition.com/concepts/data-engineering/lsh

## manifest

A manifest is a metadata file in an Apache Iceberg table that lists some of the table's data or delete files, with column statistics for each. A query engine reads it to skip files that can't hold matching rows.

- Also: manifests
- The same as: https://rollingedition.com/concepts/data-engineering/manifest
- Comes before: metrics mode
- Comes before: trace
- Defined in: [Remove the files no snapshot references](retention-consent-erasure.md#remove-unreferenced-files)
- Address: https://rollingedition.com/concepts/data-warehousing/manifest

## masking flag

The masking flag, in OpenLineage's column lineage, is a true-or-false mark on the link from an input column to an output column. It says that the value was obfuscated on the way, such as by a hash, not whether it can still be traced to a person.

- Part of: columnLineage facet
- Defined in: [Propose classifications from lineage](lineage-from-pipelines.md#classifications-from-lineage)
- Address: https://rollingedition.com/concepts/data-pipelines/masking-flag

## merge-on-read

Merge-on-read is a way for a table format to apply deletes and updates: the writer leaves the data files alone and records the changes in separate small files. Writes are cheap, and every read has to combine the two.

- Contrasts with: copy-on-write
- The same as: https://rollingedition.com/concepts/data-engineering/merge-on-read
- Defined in: [Delete expired rows with row deletes](retention-consent-erasure.md#delete-expired-rows)
- Address: https://rollingedition.com/concepts/data-warehousing/merge-on-read

## metadata

Metadata is information about data, not the data itself. For a table in a catalog, it can include the table's columns and their types, who owns it, what it holds and how each column must be protected.

- Comes before: deploy
- Defined in: [Keep the metadata in a reviewed file](a-catalog-you-can-test.md#keep-metadata-in-a-reviewed-file)
- Address: https://rollingedition.com/concepts/data-governance/metadata

## metrics mode

A metrics mode, in the Apache Iceberg table format, sets how much a table's metadata records about a column's values in each data file: nothing, only counts, or also the smallest and largest values. Those help queries skip files, but they can expose personal data.

- Also: metrics modes
- True for: pyiceberg 0.12.0
- A kind of: table property
- Computed from: classification
- Defined in: [Keep personal values out of manifests](retention-consent-erasure.md#keep-values-out-of-manifests)
- Address: https://rollingedition.com/concepts/data-warehousing/metrics-mode

## migration

A migration is a change to a database's structure written as code, such as an alter table statement in a file, and kept in version control. Migrations run in order, so every copy of the database ends up with the same structure.

- Part of: scratch platform
- Defined in: [Fail the pull request that adds an unclassified column](governance-end-to-end.md#fail-the-pull-request)
- Address: https://rollingedition.com/concepts/data-warehousing/migration

## MinHash signature

A MinHash signature is a short list of numbers computed from a set, such as all the short runs of characters in a text. The share of positions where two signatures agree estimates how similar the two sets are, without comparing the sets themselves.

- Also: MinHash signatures, MinHash
- True for: datasketch 2.1.0
- Computed from: shingle
- Implemented by: datasketch 2.1.0
- Defined in: [Find near-duplicates with MinHash](governing-data-for-ai.md#near-duplicates-with-minhash)
- Address: https://rollingedition.com/concepts/data-engineering/minhash-signature

## minimum group size

A minimum group size is the smallest number of people a group must have before a report shows its values. Smaller groups are held back, because a figure about a handful of people can reveal something about one of them.

- Defined in: [Hold back small groups in reports](enforcing-policies-on-queries.md#hold-back-small-groups)
- Address: https://rollingedition.com/concepts/data-governance/minimum-group-size

## model draft

In this book, a model draft is text that a language model writes as a proposal, such as a column's description or classification, and that a person accepts, corrects or rejects before it takes effect.

- Also: model drafts
- Defined in: [Draft metadata with a local model](a-catalog-you-can-test.md#draft-descriptions-with-a-local-model)
- Address: https://rollingedition.com/concepts/data-governance/model-draft

## near-duplicate

A near-duplicate is a text or record that's almost the same as another, differing only in small edits such as formatting or a few words. Comparing for identical text misses it, so it's found by scoring similarity and setting a threshold.

- Also: near-duplicates
- Computed from: resemblance
- Computed from: candidate pair
- Defined in: [Find near-duplicates with MinHash](governing-data-for-ai.md#near-duplicates-with-minhash)
- Address: https://rollingedition.com/concepts/data-engineering/near-duplicate

## NLP engine

An NLP engine, in a personal-data detector such as Presidio, is the language-processing component beneath its rules. It splits text into words, finds names of people and places, and supplies the nearby words that can raise a match's score.

- True for: presidio-analyzer 2.2.366
- Defined in: [Run Presidio offline](finding-personal-data.md#run-presidio-offline)
- Address: https://rollingedition.com/concepts/data-governance/nlp-engine

## noise

Noise, in automated checks, means the findings that nobody needs to act on, such as false alarms and trivial warnings. It takes reviewers' time and hides the findings that matter.

- Measured from: waiver
- Measured from: finding already on main
- Defined in: [Governance in CI](governance-in-ci.md)
- Address: https://rollingedition.com/concepts/data-governance/noise

## normalized query

A normalized query is a SQL query with its literal values replaced by placeholders, so that only its structure is left. Queries that differ only in their values become identical, so a log can group them without storing the values.

- Also: normalized text
- True for: sqlglot 30.41.0
- Part of: decision record
- Defined in: [Keep values out of the record](audit-and-evidence.md#keep-values-out-of-the-record)
- Address: https://rollingedition.com/concepts/data-governance/normalized-query

## not-useful rate

The not-useful rate, a measure Google uses for its automated code checks, is the share of developers' responses to a check that mark its warnings as not useful. A high rate is a reason to fix the check or switch it off.

- Contrasts with: effective false positive
- Defined in: [Count waived findings per check](governance-in-ci.md#count-waived-findings)
- Address: https://rollingedition.com/concepts/data-governance/not-useful-rate

## overlap matching

Overlap matching is a lenient way to score a text detector: a prediction counts as right if it shares at least one character with a true span of the same type. Exact matching, by contrast, needs both ends to agree.

- Measured from: truth
- Defined in: [Measure a detector against labelled spans](finding-personal-data.md#measure-against-labelled-spans)
- Address: https://rollingedition.com/concepts/data-governance/overlap-matching

## owner

An owner, or data owner, is the team or person answerable for a dataset: its quality, its documentation and who may use it. Naming a team rather than one person keeps the role filled when people move on.

- Part of: metadata
- Comes before: platform team
- Comes before: owner rule
- Defined in: [Keep the metadata in a reviewed file](a-catalog-you-can-test.md#keep-metadata-in-a-reviewed-file)
- Address: https://rollingedition.com/concepts/data-governance/owner

## owner rule

In this book, the owner rule says that lowering a column's level of protection, changing a table's owner or moving the table to another business domain needs the approval of the team that owned the table before the change.

- Contrasts with: breaking-change checker
- A kind of: gate
- Defined in: [Ask the owner before lowering a classification](governance-in-ci.md#ask-the-owner-before-lowering)
- Address: https://rollingedition.com/concepts/data-governance/owner-rule

## partial evaluation

Partial evaluation, in a policy engine, is running a policy when some of its inputs are still unknown, such as which row is being read. It settles what it can and returns the rest as a smaller condition, which can then become a database filter.

- Contrasts with: decision
- Defined in: [Write the same rules in Cedar](access-policies-as-code.md#the-same-rules-in-cedar)
- Address: https://rollingedition.com/concepts/data-governance/partial-evaluation

## personal data

Personal data is any information about a person who can be identified, whether from a name or through something that leads to them, such as an account number or an online identifier.

- Comes before: truth
- Comes before: recognizer
- Comes before: storage limitation
- Defined in: [Keep values out of the record](audit-and-evidence.md#keep-values-out-of-the-record)
- Address: https://rollingedition.com/concepts/data-governance/personal-data

## PII

PII, or personally identifiable information, is information that can be used to identify, contact or locate a particular person, such as a name, an email address or a street address.

- Also: personally identifiable information
- Defined in: [Compare a PII model](finding-personal-data.md#compare-a-named-entity-model)
- Address: https://rollingedition.com/concepts/data-governance/pii

## PII model

A PII model is a machine learning model trained to find personally identifiable information, such as names, phone numbers and addresses, in text. Unlike a fixed pattern, it reads the words around a value, so it can find a name or an address.

- A kind of: PII
- Defined in: [Compare a PII model](finding-personal-data.md#compare-a-named-entity-model)
- Address: https://rollingedition.com/concepts/data-governance/pii-model

## platform team

A platform team is the group that builds and runs the shared systems that other teams work on, such as the data warehouse and its tools. It answers for those systems, and usually not for the data that other teams keep in them.

- Defined in: [Fail the pull request that adds an unclassified column](governance-end-to-end.md#fail-the-pull-request)
- Address: https://rollingedition.com/concepts/data-governance/platform-team

## policy

A policy, for access to data, is a set of rules that say who may do what with which tables and columns, and under what conditions. Written as code, it can be reviewed, tested and run by a program on every request.

- Also: policies
- Comes before: policy test
- Comes before: policy validation
- Defined in: [Access policies as code](access-policies-as-code.md)
- Address: https://rollingedition.com/concepts/data-governance/policy

## policy revision

A policy revision is an identifier, such as a version number or a hash, for the exact rules that an access decision was made with and the data those rules read. Logged with each decision, it shows later which version of the policy to check that decision against.

- Also: revision
- Computed from: policy
- Computed from: data document
- Part of: decision record
- Defined in: [Audit and evidence](audit-and-evidence.md)
- Address: https://rollingedition.com/concepts/data-governance/policy-revision

## policy test

A policy test is an automated check that a policy gives the expected decision for a sample request. In Open Policy Agent, it's a rule whose name starts with test_, run by the opa test command.

- Also: policy tests
- Defined in: [Unit-test the policy in Rego](access-policies-as-code.md#unit-test-the-policy-in-rego)
- Address: https://rollingedition.com/concepts/data-governance/policy-test

## policy validation

Policy validation is checking access-control policies, before they are used, against a schema that declares what they may refer to. It catches mistakes such as a misspelt attribute, which could otherwise make a rule silently never apply.

- Also: validation
- Defined in: [Write the same rules in Cedar](access-policies-as-code.md#the-same-rules-in-cedar)
- Address: https://rollingedition.com/concepts/data-governance/policy-validation

## position delete

A position delete, in Apache Iceberg, marks a row as deleted by naming its data file and its position in that file. Later reads can skip the row without comparing any values, but the writer has to find it first.

- Also: position deletes
- Contrasts with: equality delete
- Part of: merge-on-read
- A kind of: https://rollingedition.com/concepts/data-engineering/delete-file
- Defined in: [Delete expired rows with row deletes](retention-consent-erasure.md#delete-expired-rows)
- Address: https://rollingedition.com/concepts/data-warehousing/position-delete

## pre-commit hook

A pre-commit hook is a script that Git runs before each commit in a copy of a repository where it's installed, and that can stop the commit. It's used to catch problems such as formatting errors or secrets early, though whoever commits can skip it.

- Also: pre-commit hooks
- Contrasts with: gate
- Defined in: [Gate the pull request, not the commit](governance-in-ci.md#gate-the-pull-request)
- Address: https://rollingedition.com/concepts/data-engineering/pre-commit-hook

## precision

Precision is the share of a model's positive predictions that are correct: of everything it flagged, how much was what it said. High precision means few false alarms; it says nothing about the cases the model missed, which recall measures.

- Measured from: truth
- Defined in: [Measure a detector against labelled spans](finding-personal-data.md#measure-against-labelled-spans)
- Address: https://rollingedition.com/concepts/data-governance/precision

## principal

A principal is the identity a request is made under, such as a person, a service account or an application, as confirmed by the sign-in system. Access rules say what each principal may do.

- Also: principals
- Comes before: role
- Defined in: [Access policies as code](access-policies-as-code.md)
- Address: https://rollingedition.com/concepts/data-governance/principal

## property id

A property id, in the Open Data Contract Standard (ODCS), is a fixed identifier for one property, such as a column, in a data contract. Other parts of the contract can refer to it, so they keep working when the column is renamed.

- Computed from: field ID
- Defined in: [Route each domain's reviews by path](governance-in-ci.md#a-folder-and-a-code-owner-per-domain)
- Address: https://rollingedition.com/concepts/data-governance/odcs-property-id

## prov:wasDerivedFrom

prov:wasDerivedFrom is a property in PROV, the W3C's vocabulary for recording where data came from. It links a piece of data to the source it was made from, in a form that software can read.

- Contrasts with: prov:wasInfluencedBy
- Part of: dataset card
- Defined in: [Generate the dataset card from the run](governing-data-for-ai.md#generate-the-dataset-card)
- Address: https://rollingedition.com/concepts/data-governance/prov-was-derived-from

## prov:wasInfluencedBy

prov:wasInfluencedBy is a relation in PROV, the W3C's vocabulary for the origins of data, saying that one thing had some effect on another, without saying how. It can mark a source that shaped a result but didn't supply its values.

- Contrasts with: prov:wasDerivedFrom
- Part of: dataset card
- Defined in: [Generate the dataset card from the run](governing-data-for-ai.md#generate-the-dataset-card)
- Address: https://rollingedition.com/concepts/data-governance/prov-was-influenced-by

## provenance

Provenance is the record of where a piece of data or an answer came from and how it was produced: its source, the steps that made it and when. It lets someone check the result or trace a mistake back.

- Defined in: [Carry provenance on every record](governing-data-for-ai.md#carry-provenance)
- Address: https://rollingedition.com/concepts/data-governance/provenance

## pseudonym

A pseudonym, in data protection, is a stand-in for a name or another identifier, often the same one each time so that records can be matched. It hides who is meant only while nothing else, such as a lookup table or another column, gives them away.

- Also: pseudonyms
- Defined in: [Keep pseudonyms consistent with a keyed hash](governing-data-for-ai.md#consistent-pseudonyms)
- Address: https://rollingedition.com/concepts/data-governance/pseudonym

## pseudonymization

Pseudonymization replaces each identifier in data, such as a name or an email, with a stand-in, and keeps what links the two, such as a key, separately. Without the key it's harder to tell who someone is, but other columns, or a stand-in that can be guessed, may still give them away.

- A kind of: column mask
- Defined in: [Access policies as code](access-policies-as-code.md)
- Address: https://rollingedition.com/concepts/data-governance/pseudonymization

## pseudonymize

To pseudonymize data is to replace names and other identifiers with stand-in values that can be linked back to a person only with information kept separately, such as a secret key or a lookup table. A keyed hash, which mixes a secret key into the hash, is one way to do it.

- Also: keyed hash
- A kind of: column mask
- A kind of: pseudonymization
- Contrasts with: HMAC
- Defined in: [Write each mask as SQL in one place](enforcing-policies-on-queries.md#write-masks-as-sql)
- Address: https://rollingedition.com/concepts/data-governance/pseudonymize

## pseudonymous identifier

A pseudonymous identifier is an ID, such as a customer number, that names nobody by itself but leads to a person through another table. Whoever can read both can tell whose data it is.

- Also: pseudonymous ID, pseudonymous IDs
- Defined in: [Classify pseudonymous IDs for joining](a-catalog-you-can-test.md#classify-pseudonymous-ids)
- Address: https://rollingedition.com/concepts/data-governance/pseudonymous-identifier

## purpose

Purpose, in access control, is the reason given for using data, such as billing or research. A policy can allow a request made for one purpose and deny the same request made for another.

- A kind of: attribute
- Defined in: [Narrow by attribute: region, consent and purpose](access-policies-as-code.md#narrow-by-attribute)
- Address: https://rollingedition.com/concepts/data-governance/purpose

## qualify

To qualify a column in SQL is to name it with the table it belongs to, such as orders.total instead of total. Tools do this by looking each column up in the schema, which also exposes columns that don't exist.

- True for: sqlglot 30.41.0
- Implemented by: sqlglot 30.41.0
- The same as: https://rollingedition.com/concepts/artificial-intelligence/column-qualification
- Defined in: [Find every table and column a query reads](enforcing-policies-on-queries.md#find-what-a-query-reads)
- Address: https://rollingedition.com/concepts/data-engineering/qualify

## recall

Recall is the share of all the true cases in a dataset that a model or detector finds. A fraud detector that catches 80 of 100 real frauds has a recall of 80%, however many false alarms it raises.

- Measured from: truth
- Close to: https://rollingedition.com/concepts/llm-evaluation/true-positive-rate
- Defined in: [Measure a detector against labelled spans](finding-personal-data.md#measure-against-labelled-spans)
- Address: https://rollingedition.com/concepts/data-governance/recall

## recognizer

A recognizer, in the open-source Presidio library for finding personal data, is a component that detects certain kinds of entity in text, such as phone numbers or names. Some use patterns and checksums, others a trained model.

- Also: recognizers
- True for: presidio-analyzer 2.2.366
- Implemented by: presidio-analyzer 2.2.366
- Defined in: [Run Presidio offline](finding-personal-data.md#run-presidio-offline)
- Address: https://rollingedition.com/concepts/data-governance/recognizer

## recording manifest

In this book, a recording manifest is the file kept beside saved model outputs that names the model, its revision, the settings and a hash of the prompts, so that anyone can make the recording again and compare.

- Part of: https://rollingedition.com/concepts/artificial-intelligence/recording
- Defined in: [Draft metadata with a local model](a-catalog-you-can-test.md#draft-descriptions-with-a-local-model)
- Address: https://rollingedition.com/concepts/data-governance/recording-manifest

## redact

To redact a value is to replace it with nothing, or with a marker that says something was removed, so that none of it is left to read. Unlike a hash, it leaves nothing to match rows on.

- A kind of: column mask
- Defined in: [Write each mask as SQL in one place](enforcing-policies-on-queries.md#write-masks-as-sql)
- Address: https://rollingedition.com/concepts/data-governance/redact

## redact_contacts

redact_contacts is this book's name for a mask that replaces email addresses and long runs of digits in free text with the placeholders [email] and [phone].

- A kind of: column mask
- Defined in: [Write each mask as SQL in one place](enforcing-policies-on-queries.md#write-masks-as-sql)
- Address: https://rollingedition.com/concepts/data-governance/redact-contacts

## resemblance

Resemblance is a measure, from 0 to 1, of how much two documents overlap: the number of different short runs of words or characters (shingles) they share, divided by the number that appear in either. It is used to find near-duplicates.

- Computed from: shingle
- Defined in: [Find near-duplicates with MinHash](governing-data-for-ai.md#near-duplicates-with-minhash)
- Address: https://rollingedition.com/concepts/data-engineering/resemblance

## retention

Retention is how long a kind of data is kept before it is deleted. Keeping less limits both the cost and what a leak can expose.

- Defined in: [Retention, consent and erasure](retention-consent-erasure.md)
- Address: https://rollingedition.com/concepts/data-governance/retention

## retention rule

A retention rule says how long one kind of data is kept before it's deleted, from which date the time counts, and which rows it applies to.

- Also: retention rules
- Part of: retention
- Defined in: [Keep retention rules in a reviewed file](retention-consent-erasure.md#retention-rules-in-a-file)
- Address: https://rollingedition.com/concepts/data-governance/retention-rule

## rewritten digest

In this book, the rewritten digest is a fingerprint, made with a secret key, of the SQL sent to the database once the access rules have been added to a query. The audit log keeps it in place of that SQL, so that an entry can be matched with the database's own log.

- Computed from: HMAC
- Computed from: table rewrite
- Part of: decision record
- Defined in: [Keep values out of the record](audit-and-evidence.md#keep-values-out-of-the-record)
- Address: https://rollingedition.com/concepts/data-governance/rewritten-digest

## role

A role is a named set of access permissions tied to a job, such as analyst or support agent. People are given the role instead of individual permissions, so changing the role changes access for everyone who holds it.

- Also: roles
- A kind of: attribute
- Comes before: role-based access control
- Defined in: [Access policies as code](access-policies-as-code.md)
- Address: https://rollingedition.com/concepts/data-governance/role

## role explosion

Role explosion is what happens in role-based access control when each combination of job, region and exception needs its own role, until there are too many roles to manage. Rules based on attributes are one way out.

- Contrasts with: attribute-based access control
- Defined in: [Narrow by attribute: region, consent and purpose](access-policies-as-code.md#narrow-by-attribute)
- Address: https://rollingedition.com/concepts/data-governance/role-explosion

## role-based access control

Role-based access control gives permissions to roles, such as analyst or support agent, and then gives people roles, instead of granting each person access one by one. When someone changes jobs, replacing their old role changes all the permissions that came with it.

- Also: RBAC
- Contrasts with: attribute-based access control
- Defined in: [Deny by default, then allow by role](access-policies-as-code.md#deny-by-default-then-allow-by-role)
- Address: https://rollingedition.com/concepts/data-governance/role-based-access-control

## row filter

A row filter is an access rule attached to a table that adds a condition, such as region = 'EMEA', to every query that reads it. Each user or role sees only the rows they may see, as long as every query goes through whatever applies the filter: the database, or code in front of it.

- Also: row filters
- Part of: decision document
- Computed from: attribute
- Comes before: security barrier
- Defined in: [Access policies as code](access-policies-as-code.md)
- Address: https://rollingedition.com/concepts/data-governance/row-filter

## run

A run, in OpenLineage's standard for recording data lineage, is one execution of a job, with its own unique ID. A job that runs every night keeps one name and gets a new run each night.

- Also: runs
- Part of: job
- Comes before: run event
- Comes before: provenance
- Defined in: [Send a run event from every pipeline](lineage-from-pipelines.md#send-run-events)
- Address: https://rollingedition.com/concepts/data-pipelines/run

## run event

A run event is a message that tells a data-lineage system, in the OpenLineage format, what one execution of a job is doing: that it started, is running, completed, failed or was aborted, often with the datasets it read and wrote.

- Also: run events
- Defined in: [Send a run event from every pipeline](lineage-from-pipelines.md#send-run-events)
- Address: https://rollingedition.com/concepts/data-pipelines/run-event

## scratch platform

In this book, a scratch platform is a temporary copy of a data platform, built to check a proposed change and thrown away afterwards. Tests run against it show what the change would do without touching the real one.

- Also: scratch platforms
- A kind of: catalog
- Computed from: checkout
- Defined in: [Governance in CI](governance-in-ci.md)
- Address: https://rollingedition.com/concepts/data-governance/scratch-platform

## security barrier

A security barrier, in the PostgreSQL database, is an option that makes a view's own row filters run before any condition in a user's query that could reveal a row's values. Without it, such a condition can run first and leak rows the view hides.

- Also: security_barrier
- Defined in: [Gate every column on the row filters](enforcing-policies-on-queries.md#gate-columns-on-row-filters)
- Address: https://rollingedition.com/concepts/data-governance/security-barrier

## semi-join

A semi-join keeps the rows of one table that have at least one match in another, without adding the other table's columns or repeating rows. In SQL it's often written as an IN with a subquery.

- A kind of: row filter
- Defined in: [Build row filters from the decision's data](enforcing-policies-on-queries.md#build-row-filters-from-data)
- Address: https://rollingedition.com/concepts/data-engineering/semi-join

## shared module

In this book, a shared module is a file of Python code that many of the examples use, kept in one folder and open to read.

- Also: shared modules
- The same as: https://rollingedition.com/concepts/artificial-intelligence/shared-module
- Defined in: [Governance end to end](governance-end-to-end.md)
- Address: https://rollingedition.com/concepts/data-engineering/shared-module

## shingle

A shingle is a short run of consecutive words or characters in a text, taken at every position so that neighbouring shingles overlap. Comparing two texts' sets of shingles shows how much of their wording they share.

- Also: shingles
- Defined in: [Find near-duplicates with MinHash](governing-data-for-ai.md#near-duplicates-with-minhash)
- Address: https://rollingedition.com/concepts/data-engineering/shingle

## skip on error

Skip on error is the rule in the Cedar policy language that a policy whose evaluation fails is ignored, and the decision comes from the remaining policies. An error in a policy that forbids something can therefore let a request through.

- Defined in: [Write the same rules in Cedar](access-policies-as-code.md#the-same-rules-in-cedar)
- Address: https://rollingedition.com/concepts/data-governance/skip-on-error

## snapshot expiry

Snapshot expiry removes old versions of a table, called snapshots, from the table's metadata, so queries can no longer go back to them. Data files that no remaining snapshot uses can then be deleted to free storage.

- Also: expiry
- True for: pyiceberg 0.12.0
- The same as: https://rollingedition.com/concepts/data-engineering/expiry
- Part of: erasure
- Defined in: [Remove the files no snapshot references](retention-consent-erasure.md#remove-unreferenced-files)
- Address: https://rollingedition.com/concepts/data-warehousing/snapshot-expiry

## source allowlist

In this book, a source allowlist is a list of the only kinds of source that a query may read from, such as the catalog's tables. A query that reads from anything else, at any level of nesting, such as a file or a function that returns a table, is denied.

- Part of: enforcement layer
- Defined in: [Allow only catalog tables, CTEs and subqueries](enforcing-policies-on-queries.md#allow-only-catalog-sources)
- Address: https://rollingedition.com/concepts/data-governance/source-allowlist

## storage limitation

Storage limitation is the data-protection principle of keeping information that identifies people only as long as the purpose it's used for needs it. After that, it's deleted, or changed so that it no longer identifies anyone.

- Defined in: [Keep retention rules in a reviewed file](retention-consent-erasure.md#retention-rules-in-a-file)
- Address: https://rollingedition.com/concepts/data-governance/storage-limitation

## table property

A table property is a named setting stored in a table's metadata, as a pair of strings. Some control how the data is read and written, such as the file format; others are notes that people or tools add, such as the table's owner.

- Also: table properties
- True for: pyiceberg 0.12.0
- Defined in: [Write descriptions into the table's schema](a-catalog-you-can-test.md#write-descriptions-into-the-schema)
- Address: https://rollingedition.com/concepts/data-warehousing/table-property

## table rewrite

In this book, a table rewrite is the step that replaces each table named in a user's query with a subquery that returns only the rows that user may see, with the columns they may not see masked.

- Part of: enforcement layer
- Computed from: decision document
- Defined in: [Replace each table with a filtered, masked subquery](enforcing-policies-on-queries.md#replace-each-table)
- Address: https://rollingedition.com/concepts/data-governance/table-rewrite

## tamper-evident

A log is tamper-evident when a change to it can be detected, though not prevented. Detecting one takes something trusted to check against, such as a hash kept where the person changing the log can't reach it.

- Defined in: [Audit and evidence](audit-and-evidence.md)
- Address: https://rollingedition.com/concepts/data-governance/tamper-evident

## trace

A person's traces, in this book, are the IDs of their rows and the first characters of each value that identifies them, such as a name or an email, noted before their data is erased so that the files can be searched for them afterwards.

- Also: traces
- Comes before: erasure scan
- Defined in: [Prove the erasure by reading every file](retention-consent-erasure.md#verify-the-erasure)
- Address: https://rollingedition.com/concepts/data-governance/trace

## truth

Truth, or ground truth, is the set of correct answers that a system's output is scored against, such as text in which people have marked every personal detail. The score can only be as reliable as those answers.

- Defined in: [Finding personal data](finding-personal-data.md)
- Address: https://rollingedition.com/concepts/data-governance/truth

## type promotion

A type promotion changes a table column to a wider type that can hold every existing value, such as int to long. Open table formats such as Apache Iceberg allow it without rewriting data files, because old values can still be read correctly.

- Also: type promotions
- Defined in: [Report what a schema change reaches](governance-in-ci.md#report-what-a-schema-change-reaches)
- Address: https://rollingedition.com/concepts/data-warehousing/type-promotion

## undefined

Undefined, in the Rego policy language, means having no value at all, which isn't the same as false. A rule that gives a single value is undefined when its conditions aren't met, unless a default gives it one.

- Comes before: deny by default
- Defined in: [Deny by default, then allow by role](access-policies-as-code.md#deny-by-default-then-allow-by-role)
- Address: https://rollingedition.com/concepts/data-governance/undefined

## unreferenced file

An unreferenced file, or orphan file, is a file in a table's storage that no snapshot, or saved version, of the table points to, such as one left behind by a failed write. Queries never read it, but it still holds its data until something deletes it.

- Also: unreferenced files, orphan file, orphan files
- The same as: https://rollingedition.com/concepts/data-engineering/orphan
- Defined in: [Remove the files no snapshot references](retention-consent-erasure.md#remove-unreferenced-files)
- Address: https://rollingedition.com/concepts/data-warehousing/unreferenced-file

## waiver

A waiver is a recorded decision to accept a known breach of a rule instead of fixing it, usually with a reason, an owner and an end date. It lets a check pass without hiding the problem.

- Also: waivers
- Defined in: [Count waived findings per check](governance-in-ci.md#count-waived-findings)
- Address: https://rollingedition.com/concepts/data-governance/waiver
