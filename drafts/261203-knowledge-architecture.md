---
template: explainer
version: 0.1.0
summary: "The knowledge architecture for the AI workspace: the world an agent answers to, five stores split by how their content changes (knowledge, episodes, know-how, intentions, purpose), the processes that run over them, learning as a loop, and the format each store is written in. Tested by sorting 1,651 units of the workspace's real files."
created: 2026-12-03
last_updated: 2026-12-03
maintainer: rowan-anicca
status: draft
---

# The knowledge architecture

An agent reaches a goal in a stated area when it can find out what is needed, plan, act, remember, judge when it
is done, keep its bearings over a long effort, and improve. That takes five stores, the processes that run over
them, and a file format for each store that an agent can read and check.

## Five stores, split by how they change

Two kinds of content belong in different stores when they change in different ways. A fact is replaced when a
newer one arrives, and the old version is kept. An event is only ever added to. An open commitment must never
fade. This test comes from Roynard's 2026 paper on cognitive architectures for agents.

| Store | Holds | Changes by |
|---|---|---|
| Knowledge | What is true | Replaced, history kept |
| Episodes | What happened | Added to; fades |
| Know-how | How to act | Revised on evidence |
| Intentions | What we committed to | Opened, amended, closed |
| Purpose | What is wanted | Revised by its owner |

Outside the stores sits the world: systems of record, outside documents, live data and people. It is the ground
truth. Knowledge keeps the map of where each truth lives and which copy counts. Each call to a model works from
a working context assembled fresh from the stores, and nothing in it is kept.

<!-- diagram: knowledge-architecture -->
```mermaid
flowchart TD
  W["World<br/>ground truth"]
  C["Working context<br/>rebuilt every call"]
  P["Purpose<br/>what is wanted"]
  I["Intentions<br/>what we committed to"]
  K["Knowledge<br/>what is true"]
  H["Know-how<br/>how to act"]
  E["Episodes<br/>what happened"]
  W -->|perceive| C
  P -->|plan| I
  I --> C
  K --> C
  H --> C
  C -->|act| W
  C -->|record| E
  E -->|learn| K
  E -->|learn| H
```

## What each store contains

- **Knowledge:** vocabulary, facts and entities, rules of the world (decision tables, lifecycles, contract
  terms), specifications of things being built, the source map, and decision records.
- **Episodes:** transcripts and git history, events with their inputs and outputs, cases with their outcome,
  findings, and daily digests.
- **Know-how:** skills and procedures, scripts, the rules of our own conduct, lessons, quality and taste
  judges, templates, and a record of where the agent tends to err.
- **Intentions:** the goal of an effort, the definition of done, the plan, next actions and whose move it is,
  what we are waiting on, reminders, assumptions and risks to watch, and open hypotheses.
- **Purpose:** standing goals, priorities, values, taste (stated and shown by examples), and identity.

A rule about the world is knowledge, and a rule about our own conduct is know-how. A goal that closes when met is
an intention, and a standard that never closes is purpose. A lesson is know-how learned from an episode.

## Learning is a loop over the stores

Learning keeps nothing of its own. A hypothesis is an intention with a prediction. Acting on it produces episodes.
Judging compares the outcome with the prediction. The revision then lands where the evidence reaches: a new plan,
a corrected fact, a better method, or a question to the owner about the goal itself.

## The format for each store

| Store | Format |
|---|---|
| Knowledge | LinkML schemas and data |
| Episodes | Append-only event log |
| Know-how | Skill files with contracts |
| Intentions | Typed work records |
| Purpose | Principles and examples |

- **Knowledge** is written once in LinkML, which generates the formal checks (OWL, SHACL, JSON Schema). Each
  fact carries its source and the dates it held.
- **Episodes** are one line per event, recording what was used, what was produced, by whom, and when.
- **Know-how** follows the agent skills standard: each skill states its inputs, outputs and when it is done.
  Lessons carry how much evidence supports them.
- **Intentions** are typed records: goal, objective, work package, exit test, assumption, risk.
  Done means every exit test passes, judged by a checker who did not build the work.
- **Purpose** is a principles file plus labelled examples of good and bad work, so taste can be checked.

Every record also carries five attributes: its source, its status (proposed, in effect or retired), how sure we
are of it, the dates it held, and who it applies to.

## How it was tested

Of 1,651 units of the workspace's real files, from rules and lessons to transcripts and indexes, 4 fit no store
and 7 to 8% fit awkwardly. A blind second labeller agreed on 83% of a 142-unit sample. The awkward cases were
open commitments and record details such as source and status, which is why intentions are a store of their own
and every record carries attributes. Classic cognitive architectures agree on the intentions store: Soar, ACT-R
and belief-desire-intention agents all keep goals apart from facts and memories.

## What it changes in the workspace

- Open work lives in about seven places today, with no shared form. It moves into one store of intentions.
- One fact often sits in four files. Knowledge gets one home per fact, with replacement and history.
- Lessons mix an incident, a rule and a reason. Each part moves to its own store, linked.
- Status pages and indexes become generated views, so they cannot drift from what they summarise.
