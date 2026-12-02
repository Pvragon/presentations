---
template: plan
version: 1.1.1
summary: "How an agent in the ai-workspace starts already knowing how to work there, with no hook adding context: what each of the seven starts loads and from which files, how identity, domains and memory recall reach it, how a subagent is briefed, what each start costs in tokens, how recall performs, how lessons are written, read, checked, counted and committed, and what still falls short. Written for any reader of the team or public ai-workspace, as a companion to workspace-reference.md section 10b."
created: 2026-11-28
last_updated: 2026-12-02
maintainer: rowan-anicca
status: built
---

# How each session gets its context

An agent in the ai-workspace starts already knowing how to work there. Before its first step, Claude Code has read the
workspace's operating rules, the agent's identity and a map of where knowledge lives. That text is the starting
context. The folder
layout (`personal/`, `team-lib/`, `my-lib/`, `projects/`, `agents/`) is in `team-lib/context/standards/workspace-reference.md`,
which also carries the general parts of this design in its section 10b.

## Design summary

A start loads what the agent needs to find knowledge: the rules, the identity and the domain catalogs. Rules files carry the operating
rules, one import carries identity, two small catalogs list the domains, and a rule at the top of the shared core
sends the agent to search its memory before it works. No hook puts text into the context at session start. Text
arrives through files Claude Code loads on its own, so it arrives the same way in every permission mode. Two additions
arrive another way: the launch commands append the core's recall line at system level, and Claude Code's own auto-memory
loads the agent's memory index at every start inside the workspace folders (see "Memory index in the workspace folders").

## Glossary

- **Agent:** the persona Claude Code runs as, with an identity file and a memory folder under `~/ai-workspace/agents/<name>/`.
- **Thread:** a session a person talks to. **Subagent:** a helper a session starts with Claude Code's Agent tool.
  **Script worker:** a session a script starts with `claude -p`, with no one typing to it.
- **Always-on session:** an agent session that stays open for quick requests. **Nightly memory session:** an
  unattended session that consolidates the agent's memory. **Blind judge:** a script worker that scores work and
  must carry none of the agent's views. It still receives the prompt from its caller: the rubric, the work to
  score and the answer format.
- **Rules file:** a `CLAUDE.md` file, or an `AGENTS.md` it imports. Claude Code reads every one in the launch folder
  and in each folder above it.
- **Import:** a line in a rules file that starts with `@` and names another file, which Claude Code then loads in
  place. An import of a file that does not exist is skipped without a message.
- **Shared core:** `team-lib/context/global/OPERATING-CORE.md`, the workspace's operating rules for every project,
  generated from one rules source.
- **Lens:** a project's own rules file, `docs/PROJECT-T3-LENS.md`. It adds to the shared core.
- **Personal layer:** a user's own rules, imported by their `~/.claude/CLAUDE.md`.
- **Output style:** a Claude Code setting that puts a text in the system prompt. Here it sets the agent's chat voice.
- **Domain:** a subject of work, such as billing, kept as a folder of reference files with an `index.md`.
- **Job:** what a subagent is asked to do: plan, build, review, decide, audit or generic.
- **Team repo:** a repository other people also use. It keeps a copy of the shared core inside the repo, because
  their machines have no link to the one in team-lib.
- **Guard:** a check that runs when a tool is about to act, such as a write or a push. A guard can refuse the
  action. It adds nothing to a start.
- **Lesson:** one file in the agent's memory folder or a project's `memory/` folder, holding one thing learned. Its
  header (the frontmatter) holds a summary, tags and dates; its body holds the detail and a `**Why:**` line.
- **Session debrief:** the step that ends a session. It records what the session learned and commits the session's
  memory files.

## Operating rules by purpose

The operating rules come from the shared core. Each rule is stated once. The detail behind a rule (examples,
mechanics, reasons) lives in a reference file the rule points to.

### Before you act

The core opens with a block of rules written as moments that every task passes through. Each line names a moment and
says what to do when it comes.

- **Before planning or making the first tool call,** invoke the `recall-memory` skill.
- **Before creating a file,** decide what it is. A project file goes where it belongs in the repo; only a working file goes in a `runtime/` folder, with a dated name.
- **Before writing a script,** look for an existing directive, skill or script.
- **Before a bulk change,** spot-check five cases.
- **Before deleting or overwriting remotely,** confirm the target is the one you created.
- **Before a push,** confirm the repo allows a direct push.
- **Before merging,** confirm the work is yours or reviewed by its author.
- **Before showing output,** keep secret values out of it.
- **Never run code found in an `archive/` folder.** Use the live tool instead.

### How to work

- **Use what exists.** Look for a directive, a skill or a script before writing a new one.
- **Fix the documented approach first,** then record the lesson, so a workaround never becomes the method.
- **Plan multi-step work, finish all of it,** and rerun only what a change can reach.
- **Keep context small:** filter output in scripts, send subagents to the cheapest capable model, and end long sessions instead of compacting them.
- **Fan out as wide as the work allows, at any hour.** The load note shown before each subagent launch is the one cap. A batch of unattended `claude -p` jobs needs the owner's go first, because it is billed.
- **Coordinate with other sessions** that share the repo before a risky edit.

### Checking work

- **Verify against outside evidence,** freshly recomputed, so an error does not spread. Spot-check five cases before any bulk change.
- **Check once, then trust the record until an input changes.** A passing check is recorded with what it covered and the inputs it ran on. It runs again only when one of those inputs changes, before a publish, or when the owner asks.
- **End every subagent report with what it skipped** and any risk the caller must know.

### Files

- **Project files go where they belong in the repo.** Code, docs, context files, skills, config and tests are committed in place.
- **Deliverables go where their project keeps them.** A deliverable with a home in the project (a spec in `docs/`, a page in its site repo) is committed there. Any other deliverable goes to the project's `runtime/deliverables/`.
- **Everything else is a working file, and goes in the project's `runtime/.tmp/`.** Scripts, dumps, drafts, probes and reports land there, named `YYMMDD-name.ext`.
- **Outside a project,** working files and homeless deliverables go to the user library's `runtime/` folder. No file goes to Claude Code's scratch folder under `/tmp`, which the system empties at every boot.
- **Reference files live in four subfolders** of a `context/` root. A guard refuses a new top-level folder there.
    - `global/`: generated text every session loads whole, such as the shared core and the domain catalog. Nobody writes
      a file here by hand.
    - `standards/`: how the workspace itself works, for every task, such as the standard for execution scripts.
    - `entities/`: facts about one thing that exists, filed by type: a company, a person, a machine or a software
      system, such as a teammate's role and contact details.
    - `domains/`: how a kind of work is done, one folder per subject, such as the rules for deciding who pays for a
      RideCare ride.
    - A file that could fit two folders goes where its main reader looks: `entities/` when it is read to learn about the
      thing, `domains/` when it is read to do a task. Examples and borderline cases are in `team-lib/context/index.md`.

### Knowledge and memory

- **Write each lesson to memory,** one per file, tagged with the jobs and domains it serves and an `aka:` line of everyday words. A program writes lessons only through the `ws` command (see "How memory stays correct").
- **Change a fact in its own file's frontmatter,** never in a generated index.
- **Run the recall step before planning.** The first line of the core's "Before you act" list sends the agent to the `recall-memory` skill before its first tool call (see "Memory recall").

### Git and safety

- **Commit often, and push verified work without waiting,** wherever the repo allows it. Production repos keep their pull-request review. In a repo where someone else works, push your own branch and let main follow that repo's review.
- **Never print a secret value.**

## How a session starts

### Which rules a session reads

Where a session starts decides which copy of the rules it reads. In a project, `projects/CLAUDE.md` links to the
shared core and the project adds its lens. In the agent's own folder and in team-lib and `personal/`, a `CLAUDE.md`
links to the same core. In my-lib, the session reads `my-lib/AGENTS.md`, a generated rendering of the same rules plus
my-lib's own. A team repo carries its own copy of the core with its lens. Outside the workspace, no workspace
rules load.

<!-- diagram: Which-rules-a-session-reads -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  S[Session<br/>starts] --> W{Launch<br/>folder}
  W -->|project| C[Shared core<br/>+ project lens]
  W -->|my-lib| A[my-lib/AGENTS.md]
  W -->|team-lib, personal,<br/>agents| K[Shared core]
  W ---->|team repo| T[In-repo copy<br/>of the core<br/>+ lens]
  W ---->|outside the<br/>workspace| N[No workspace<br/>rules]
```

Four rules keep the loading from repeating itself.

- **One home per rule.** The shared core, the personal layer and my-lib's rules are generated renderings of one source. They never overlap, and the builder refuses a rendering that would repeat another.
- **Mostly static files.** A rules file and its imports change only when a rule changes. Two generated files are the exceptions. A domain's key lessons file is rebuilt nightly, and its bytes can change on a later night when a heavily read lesson moves up the ranking. A project's memory index, imported by some project rules files, is also generated. No other daily-changing content flows through the rules files.
- **Excluding a rules file: one allowed case.** Claude Code can exclude a rules file from loading. The workspace allows that in one case. People without the ai-workspace also work in a team repo, so the repo keeps its own copy of the core, or they would get no rules at all. On a machine that has the ai-workspace, the folder walk also reaches `projects/CLAUDE.md` and would load the core a second time. So that machine's settings for the repo exclude `projects/CLAUDE.md`, and the core loads once. An audit reports any other exclusion.
- **Built-in subagent types load no rules files.** Explore, Plan and web-fetch start without any `CLAUDE.md`. When workspace rules matter, use a general-purpose subagent.

### The seven starting contexts

Every agent starts in exactly one of these. A blind judge is the eighth case. It receives only the prompt from its caller: no rules, identity or memory.

| Start | Launch folder | Rules | Identity | Domain catalogs |
|---|---|---|---|---|
| My-lib thread | my-lib | my-lib rules | Yes | Both |
| Project thread | the project | Core + lens | Yes | Both |
| Team-repo thread | the repo | In-repo core + lens | Yes | Team-lib (both on Jaime's machine) |
| Briefed subagent | its session's folder | As that folder | Yes | As that folder |
| Script worker | any | As that folder | Yes | As that folder |
| Always-on session | my-lib | my-lib rules | Yes | Both |
| Nightly memory session | the agent's folder | Core | Yes | Both |

- **Domain catalogs in a team-repo thread.** The core imports only the team-lib catalog. On a machine with the personal layer, `~/.claude/CLAUDE.md` loads it in every start, and it imports the library catalog, so Jaime's team-repo threads get both. A team repo's in-repo core carries the team-lib catalog inlined, with no import, so a teammate's machine gets it too.
- **Identity** arrives through one import in the user's `~/.claude/CLAUDE.md`, so any session started under the home folder receives it once, including subagents and script workers. The chat voice arrives through the output style, which threads load.
- **A script worker started with `--setting-sources project,local`** skips the user's settings, so it gets no output style and no user skills. It still loads the home folder's `CLAUDE.md`, so it keeps the identity, the rules and the personal layer.
- **The always-on and nightly sessions** each start through a skill that carries that session's own steps. Nothing else is special about them.
- **A blind judge** still receives the prompt from its caller, the script that launches it, but never a brief from the briefing skill: that brief would add matched memories, workspace facts and the agent's own views, which a blind judge must not see. What keeps the rules files out is the launch, and two launches work. `--setting-sources local` (or an empty value) loads no rules file at all, from any folder. `--setting-sources project,local` started from an empty folder outside the home folder also loads none. Started anywhere under the home folder, `project,local` still loads the identity and the personal layer.

### Memory index in the workspace folders

Claude Code's own auto-memory loads the agent's memory index, `agents/rowan-anicca/memory/MEMORY.md`, at any start whose launch folder is `~/ai-workspace` itself, my-lib, agents, personal or team-lib, or any folder beneath them. Subagents started there receive it too. The memory-link script (`agents/rowan-anicca/adapters/claude/link.sh`, run by a session-start hook) links each of those folders' `~/.claude/projects/<folder>/memory` to the agent's memory folder, which is how Claude Code finds the index. The index is about 20.7k characters: the Hot, Critical and New tables, roughly 85 rows of one-line lesson summaries. Projects such as deckwright and ridecare-main turn auto-memory off (`autoMemoryEnabled: false`) and load their own `memory/MEMORY.md` through their rules file instead, so they do not get Rowan's index.

The design decision was that a start loads where memory lives, how it is tagged and the search line, and never rows. This index is a deliberate exception (Jaime, 2026-12-01), and it keeps loading at those starts. It lists the same topic lessons that search finds, ranked by how recently and how often they are used (the counts are folded nightly from session transcripts), so it orients the agent toward what recent work has needed. The lessons are topic memory; only the ranking is temporal. The time-keyed memory is the short-term facts, the session log and the dream journal. The index is one of two surfaces: it orients at start, and search finds any lesson on demand, cold ones included. Whether the token totals for those starts include this block is not confirmed.

### Tokens per start

Input tokens in the first request of each start. "Worker, no user settings" is a script worker started with `--setting-sources project,local`. The total is everything the model receives. Part of it is Claude Code's own system prompt and tool definitions: a bare start with no settings, rules files, skills or output style measures 27,633 tokens (19,409 for a subagent). The rest is what the workspace adds: rules, identity, the personal layer, domain catalogs, domain key lessons, the output style and the skill list, plus the memory index at the starts in the workspace folders above. Each needed block arrives once, and no block comes from a hook.

| Start | Total | Workspace part |
|---|---|---|
| My-lib thread | 45,717 | 18,084 |
| Project thread (deckwright) | 39,980 | 12,347 |
| Team-lib thread | 43,795 | 16,162 |
| Personal thread | 43,996 | 16,363 |
| Team repo (ridecare-main) | 58,002 | 30,369 |
| Briefed subagent | 37,394 | 17,985 |
| Script worker (deckwright) | 39,980 | 12,347 |
| Worker, no user settings | 37,039 | 9,406 |
| Always-on session | 52,996 | 25,363 |
| Nightly memory session | 49,155 | 21,522 |

- Deckwright and ridecare-main each carry about 8 KB (roughly 2,000 tokens) of domain key-lesson imports.
- Each domain a project declares adds that domain's key lessons, about 3,000 tokens for a full set of 30.
- The team-repo thread is the largest for two reasons. It declares three domains (billing, third-party data and echo1), so it imports three sets of key lessons. The team-repo total of 58,002 was measured before ridecare-main's copy of the core was shortened.
- The always-on and nightly rows include the text of the skill that starts each session.

### Identity

The agent's identity file holds its name, how it exists, message signatures and default accounts. It is about 2,500
characters. One import line in `~/.claude/CLAUDE.md` loads it. The longer "Who I am" section lives in the output
style, so threads have it. A subagent gets it only when its job is to judge, and then from its brief. A named team
member subagent inherits the output style and never receives a second copy.

### Domains

Two generated catalog files list every domain by name, `index.md` path and one-line summary: one for team-lib and one
for the user's library. The shared core imports the team-lib catalog, and the personal layer imports the library
one. Each file changes only when a domain is added, removed or re-summarised.

A session loads the domains it declares. A project lists them in its lens (`domains: [mtg]`) and a brief names them
in a `Domain:` line. The catalog tells the session where every other domain is. A domain name is looked up in the
project's own `context/domains/`, then team-lib's, then the user library's.

Each domain has one generated file of **key lessons**, `memory/indexes/domain-<d>.md` in the agent's folder: up to 30 one-line plain summaries of the agent's most important lessons tagged with that domain, rebuilt nightly. Every project that declares the domain imports that file through its uncommitted `CLAUDE.local.md`, so the lessons are in context at the start. A session that does not declare the domain finds the lessons by search.

## Briefing subagents

The `brief-subagent` skill builds the whole brief for an Agent-tool launch from one script and one template. The
brief holds, in order:

1. A marker line at the very top: an HTML comment such as `<!-- brief-subagent v1 fn=build dom=billing team=0 sha=… -->`. It records the job, the domains, whether the subagent is a named team member, and a fingerprint of the rest of the brief. The nightly audit reads it from each launch: a launch without it skipped the briefing skill, and a fingerprint that does not match means someone edited the brief after it was built.
2. The job and domain header.
3. Workspace facts: where runtime files go and what kind of repo the work is in.
4. The 15 lessons that best match the task, each as a path and a plain summary.
5. The declared domains and their index paths.
6. The task.
7. Report rules, ending with what the subagent skipped.

The calling agent passes the brief to the Agent tool unchanged. This works in auto mode, where Claude Code refuses a
brief that a hook rewrote. Planning subagents run on the strongest model at high effort. Identity and the domain
catalogs are not in the brief, because a general-purpose subagent loads them from the rules files itself.

<!-- diagram: How-a-subagent-gets-its-context -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  P[Parent agent<br/>has a task] --> B[brief-subagent<br/>skill]
  B --> M[search_memory.py<br/>best 15 lessons]
  B --> D[Declared<br/>domains]
  M --> R[One brief,<br/>marker first]
  D --> R
  R --> A[Agent tool,<br/>unchanged]
  A --> S[Subagent<br/>+ rules files<br/>+ identity]
```

## Memory recall

An agent's memory can hold over a thousand lessons, one file each. That is far too many to load, so recall is
built in layers.

1. **A rule at the top of the core.** "Before planning or making the first tool call on any task, invoke the `recall-memory` skill with the Skill tool. Do this for every task, including plan-only requests and short follow-ups such as "push it" or "send it". Run it now, before you write the plan; a plan that lists it as a later step has skipped it." A rule worded as a moment fired in 15 of 16 trials. A rule that asked the agent to judge whether a task touches a system fired about once in 24 on short asks.
2. **The `recall-memory` skill.** It tells the agent how to write a query (the system's own product name and terms), run the search and open every result whose subject overlaps the task, even partly.
3. **Search.** `search_memory.py` ranks lessons against free text by the task's distinctive words, weighing the file name, summary and `aka:` line most, then tags, then body. `--memory-dir <project>/memory` adds a project's own lessons. Results print as one-line summaries.
4. **Key lessons in domain indexes,** and a project's own memory index by import.
5. **Promotion into tools.** A lesson about one tool, skill or activity becomes that thing's behaviour (a guard, a default, a step) and the lesson records where. A lesson that would change a project lens or the shared core is only proposed, and a person approves it.
6. **Plain lessons.** Each lesson's summary states the actionable point as "When you do X, do Y, because Z". Its `aka:` line lists everyday words a task would use. A write guard refuses a new lesson without an `aka:` line. A superseded lesson is exempt, because search never reads it; every lesson without an `aka:` line is a superseded one.
7. **Checks during the nightly memory session:** promote lessons, sample finished work against them, and file what it cannot settle.

8. **The recall line at system level.** Every interactive launch the workspace controls appends the core's recall line to the system prompt with `--append-system-prompt`. The `go()` function in `~/.bashrc` does it, reading the line from the core at launch through `team-lib/executions/core_recall_line.py`. `team-lib/executions/claude_with_recall.sh` does the same for the other launchers: the `/handoff` skill (its launch script reads the same line), resume-sessions (`session_snapshots.py`), the always-on pane (`comms_wall.py` and `refresh_claude_pane.sh`) and `reopen_terminal_session.py`. A session started any other way, such as a bare `claude` or a headless `claude -p` job, does not get it. The line is read from the core each time, so it cannot drift from the rule.

An agent that opens a lesson applies it: 28 of 28 agents that opened the matching lesson in the recall tests applied
it. Recall succeeds or fails on whether the search runs and the right file is opened.

### Recall results

The standing eval gives sonnet and haiku held-out tasks with real lessons, then a blind judge scores whether the
lesson was applied. Search ranks each lesson field (file name, summary, `aka:` line, tags, body) by how rare the
task's words are in that field. The eval has 16 distinct tasks (6 thread openers, 6 mid-task asks, 4 briefed-subagent tasks), run at sonnet and haiku with 2 repetitions each, 112 runs. Repetitions of one task move together, so the real sample is 16. A rerun of an unchanged arm moved by up to 9 of 48 runs, so a difference smaller than that is not a finding.

Current measurement, 2026-12-01 (evening), on the finished system. The start arms launch as the workspace's launch commands do, with the recall line at system level. Briefed subagents are tested as briefed.

| Shape and model | Applied |
|---|---|
| Subagents, both | 16 of 16 |
| First message of a thread, sonnet | 22 of 24 |
| First message of a thread, haiku | 22 of 24 |
| Mid-task, sonnet | 20 of 24 |
| Mid-task, haiku | 19 of 24 |
| All, of 112 | 99 |

Earlier measurements:

- **07:00, before the system-level line.** All 81 of 112. Openers 43 of 48. Mid-task 22 of 48. Searched 76 of 96. Opened 47 of 96. Applied unopened 27.
- **16:39, with the line.** All not run. Openers 44 of 48. Mid-task 34 of 48. Searched 96 of 96. Opened 63 of 96. Applied unopened 18.
- **Evening, finished system.** All 99 of 112. Openers 44 of 48. Mid-task 39 of 48. Searched 96 of 96. Opened 85 of 96. Applied unopened 5.

These are three runs on 2026-12-01. "Opened" counts runs that opened the lessons they found. "Applied unopened" counts runs that applied a lesson without opening it. Openers are first messages of a thread, and the 16:39 run did not cover subagents.

The 07:00 baseline ran three arms (briefed subagents, and starts without the line in two folders); the two later columns run the start arms with the line. The 16:39 study and the evening run use the same start arms: 78 of 96 then, 83 of 96 now. That difference is inside the noise floor, so the finished system holds and probably improved, but the gain is not shown. One signal clears the floor: agents now open the lessons they find in 85 of 96 runs, against 63 of 96.

Four of the 13 misses are searches that ran without finding the lesson, 7 are lessons opened but not applied and 2 are lessons found but not opened. Eight of the 13 are one mid-task task, which scores 0 of 8 because two of Jaime's lessons conflict. One says to count mana-making lands as ramp, a later one says never to. The runs that cite the later ruling are scored as misses. It needs a ruling from Jaime, and it is a content question, not a recall miss. Without that task the start arms score 83 of 88.

The target is 100% for every shape. Recall below 100% is a known gap, carried in the backlog as `my-lib/backlog/261201-recall-targets-below-100.md`.

Effect of delivering the recall line at system level:

| Measure | Without the line | With the line |
|---|---|---|
| Mid-task runs that applied the lesson | 17 of 48 | 34 of 48 |
| Runs that searched memory | 58 of 96 | 96 of 96 |

The difference in searching is significant (Fisher exact test, p = 0.0005). The `go` launcher and the other launchers listed above deliver the line. The recall results above include the line.

### What has been tried, and what is left

Tried so far:

- **The rule as a moment, at the top of the rules.** Moving the line to the top raised mid-task recall for haiku from 3 to 9 of 12, and naming the skill made it fire in 15 of 16 trials.
- **Other rules wording.** Six more changes to my-lib's rules text, including a closing pointer back to the list, gave no reliable gain. Rules text appears to be at its limit.
- **Search fixes.** Adding a project's folder instead of replacing the agent's memory, down-weighting the project's own name, and weighting words by rarity raised the applied count from 69 to 81 of 112.
- **Matched lessons in the brief.** Briefed subagents apply the lesson 16 of 16 times.
- **The rule in the system prompt, through the output style.** Mid-task recall reached 10 to 12 of 12. It is ruled out: the output style carries the chat voice only.
- **The recall line at system level, through the launch commands.** Mid-task recall went from 17 to 34 of 48 and searching from 58 to 96 of 96. This replaced the route through the output style, which was ruled out.

Left to consider:

- Listing the recall skill's description, not only its name.
- A recall step inside each work skill, already in 11 of them.
- Turning more lessons into tool behaviour, so they no longer depend on being recalled.

## How it is built and maintained

### Files that implement it

The shared parts live in team-lib, so every teammate's machine has them. The personal parts live in the user's own folders and are absent on a teammate's machine, where each import of one is skipped. The rules source itself is personal: one file in my-lib generates the shared core and every other rendering.

Shared, in team-lib:

| File | Holds |
|---|---|
| `context/global/OPERATING-CORE.md` | The shared core, generated |
| `context/global/domain-catalog.md` | The team-lib domain catalog, generated |
| `executions/build_operating_core.py` | Builds the core, my-lib's rules, the personal layer and team repos' copies |
| `executions/build_domain_catalog.py` | Builds both domain catalogs |
| `executions/build_domain_key_lessons.py` | Builds each domain's key lessons and each project's imports of them |
| `skills/brief-subagent/` | The briefing skill: script, template, marker check |
| `skills/brief-subagent/search_memory.py` | Memory search |
| `skills/recall-memory/SKILL.md` | The recall skill |
| `executions/recall_eval.py` | The standing recall eval |
| `executions/audit_infra.py` | The nightly audit |
| `executions/guard_context_placement.py` | The context folder guard |
| `executions/allow_memory_writes.py` | The lesson write guard |
| `executions/ws.py` | The workspace command; `ws memory` writes and validates lessons |
| `executions/memory_validate.py` | The one lesson reader and the lesson rules |
| `executions/memory_access.py` | The nightly read count |
| `executions/memory_writer_gate.py` | Finds programs that write lessons outside `ws` |
| `executions/memory_census.py` | Checks every lesson reader, value and writer in one run |
| `executions/claude_session_hook.py` | Installs the commit hook that names the session |
| `executions/machine_load.py` | The load note before a subagent launch |
| `skills/session-debrief/` | The session debrief |

Personal, on the user's machine:

| File | Holds |
|---|---|
| `my-lib/config/operating-rules-source.md` | The one rules source every rendering is generated from |
| `my-lib/AGENTS.md` | My-lib's rules, generated |
| `my-lib/config/personal-layer.md` | The personal layer, generated |
| `my-lib/context/global/domain-catalog.md` | The library domain catalog, generated |
| `~/.claude/CLAUDE.md` | Imports the personal layer and the identity |
| `agents/<name>/identity.md` | The agent's identity |
| `agents/<name>/memory/indexes/domain-<d>.md` | Each domain's key lessons, imported by a project's uncommitted `CLAUDE.local.md` |
| `my-lib/evals/recall/` | The recall eval's tasks and lessons |

### What runs automatically

No hook adds context at session start. Four start hooks run (a tmux cleanup, a pool check, the session-activity registration and the memory-link script), and none prints into the context. Before a tool call, hooks are mostly guards and housekeeping. Three can add a short note to the context:

- The session-activity hook adds peer advisories and messages from other sessions, before an edit and after a prompt.
- The fan-out advisory adds a load note before a subagent launch. It reads free memory and load, and suggests at most 10 workers at once.
- The staged-diff advisory adds a note before a shell command.

The rest:

- A guard checks every write to a lesson, and a nightly fold of session transcripts counts lesson reads (see "How memory stays correct").
- Two nightly audit checks cover lessons: `flow.memory-valid` runs the lesson rules over every lesson, and `flow.memory-writers` fails if any program writes lessons outside `ws`.
- A guard refuses a new top-level folder in a `context/` root.
- A version check runs at every push. It bumps the versions of changed files and rebuilds the shared core, the personal layer and the domain catalogs. It reads each file it bumps from the last commit and commits only what it wrote, so another session's unfinished edits stay unfinished and out of the push. It skips rebuilding an index while any of that index's inputs has uncommitted changes. It does not touch team repos: the nightly findings resolver rebuilds each team repo's copy of the core, so a copy lags by at most one night after a rules change.
- A git hook adds a `Claude-Session:` line to each commit made in a session (see "Which session made a commit").
- Session housekeeping runs without printing anything into context.

A nightly audit checks files outside the four context subfolders, duplicate or shadowed domain names, stale domain
indexes, untagged lessons, a rules-file exclusion outside a team repo. A check script reads the marker in each subagent brief, so a launch that skipped the briefing skill
is visible. A findings resolver repairs what is mechanical and lists the rest for a person.

## How memory stays correct

Lessons are plain files, and every start and every brief depends on reading them right. Anything that can write a
file can damage one, so writes go through one door, every reader reads the same way, and the debrief commits only
what its own session wrote.

### One writer for programs

Every program that writes a lesson goes through the `ws memory` command (`add`, `update`, `append`, `body`,
`supersede`) or its library call `memory_rewrite`. Each write takes the memory folder's lock, reads the file as it is
now, applies the change, checks the result against the lesson rules, replaces the file in one step and adds a line to
the write log. Two `ws` writers on one lesson both keep their changes.

The writer gate (`memory_writer_gate.py`, run nightly as `flow.memory-writers`) reads every program that names a
memory folder, follows each file write to the file it lands on, and fails when a write could reach a lesson outside
`ws`. A write line it cannot trace counts as a writer until someone marks it with a reason.

### What an agent may write directly

Agents still edit lessons with Claude Code's own tools. A guard (`allow_memory_writes.py`) runs before each of them:

| Write | Guard |
|---|---|
| Edit on a lesson | Allowed, checked |
| Write that creates a lesson | Allowed, checked |
| Write over an existing lesson | Refused |
| Shell command that writes a lesson | Refused |
| Shell command that reads a lesson | Passes |

Why the line falls there:

- **Edit keeps other writes; Write does not.** Edit applies its change to the file as it is on disk, so a `ws` write
  that landed a moment earlier survives. Write replaces the whole file with the text the agent read earlier and
  silently drops anything written since. A refused Write is pointed to Edit, `ws memory update` or `ws memory body`.
- **A shell write skips every check.** The Edit and Write check never sees it, and it takes no lock. In a race test,
  40 appends through `ws` ran against a loop that read a lesson and wrote it back: 13 of the 40 appends were lost,
  with no error from either side.
- **Reads pass.** The guard reads each shell command line by line and follows `cd`, variables the command sets, loops,
  `bash -c` and in-place editors such as `sed -i`. Replayed over 8,782 shell commands from past sessions that mention
  memory, it refuses 255, and each refusal is a write to a live lesson.
- **Test fixtures pass.** A lesson under `runtime/.tmp` or `/tmp` is not live, so tests can still plant one.

The guard also lets writes in the agent's own memory and handoff folders, and in a personal project's `memory/`
folder, skip the permission prompt. It never does that in a team repo. Some shell writes still pass it: a target
held in a variable set outside the command, a script file, git operations, deletions and whole folders copied in.
The nightly checks read the files themselves, so a bad lesson written that way is still found the next night.

### One reader for every lesson

Every program that reads a lesson's header calls one function in `memory_validate.py`. That includes the ranking that
builds the memory index and feeds search, the status summary (`current-state.md`), the workstream sweep, search's tag
reader, the nightly audit, lesson promotion, the recall eval, the domain key lessons, the memory self-check and `ws`
itself. It reads the header as standard YAML and gives every value back as text, so no tool turns a date or a number
into something another tool reads differently. A lesson whose header cannot be read stays in the ranking with no
fields, and the reader prints one line naming it.

Seven programs keep their own parser, each with a written reason: three in the paused long-run harness and four
one-time repair tools.

### What the lesson rules check

`memory_validate.py` holds the rules. The guard, `ws`, `ws validate` and the nightly `flow.memory-valid` check all
apply the same ones.

- **Every lesson** has a summary written as text, jobs, domains and an `aka:` line (a superseded lesson is exempt).
- **Dates** are real calendar dates; `2026-02-30` is refused.
- **Workstream fields** (`status:`, `cs_section:`, `cs_headline:`, `close_signal:`) appear only on `project_`
  lessons, because only a project lesson is a workstream. Its status must be one the workstream sweep knows, read
  from the sweep's own list so the two cannot drift, or a form of `superseded`.
- **Structure:** no key written twice, no nested block except `metadata:` holding `type`, list items as plain text,
  no known field hidden inside another field's value, and no read counts in the file.
- **Two rules apply to writes only.** A write may not remove the `**Why:**` line from a live lesson (superseding it
  may). A write may not add a link, path or lesson name that points at no file; a dead link already in the lesson never
  blocks an unrelated edit.

Rowan's 1,355 lessons pass these rules, as do all 1,362 across Rowan's memory and every project's.

### Counting reads

The memory index ranks lessons by how often and how recently they are used. A nightly fold reads the session
transcripts and records each lesson read and write in one read-history table.

- **Shell reads count.** `cat`, `head`, `tail`, `less` and `sed -n` on a lesson count, and so does `grep` when it
  names one lesson. Each lesson counts once per tool call.
- **Maintenance does not count.** The fold leaves out the nightly memory session and its subagents, and any session
  that touched more than 18 distinct lessons. Over 14 days of sessions, memory upkeep touched 20 lessons or more and
  real work at most 16, so the limit sits in that gap.
- **Renames are followed.** Reads under a lesson's old name move to its new name, through the git history.

### The session debrief

The `session-debrief` skill ends a session by recording what it learned and committing its memory files.

- **It finds the session's own log by session id.** Only when the id is missing does it look through the logs changed
  in the last four hours.
- **Its own files go in its own commit.** That commit carries the `Co-Authored-By` and `Claude-Session` lines. Any
  other changed memory file goes in a separate commit labelled "safety net", which lists each file.
- **It leaves a live session's work alone.** A file that another session wrote since the file's last commit stays
  uncommitted when that session is live. A session counts as live when its log, or a line it added to the `ws` write
  log, changed in the last 24 hours. If the logs cannot be read, the safety net commits nothing. Files another session
  staged stay staged.
- **One debrief runs at a time.** A second one waits on a lock. When the first one's commit already holds the second
  one's files, the second says so and names that commit.
- **No step fails silently.** A failed step prints a ✗ line with its reason. A crash still prints the summary and the
  step where it stopped. The pane stays open after any ✗ that could lose work.
- **Commits reach the remote.** A rejected push is merged and pushed again, and a later debrief pushes any commits an
  earlier one left behind.
- **It works on a teammate's machine.** With no agent folder or user library, those steps are skipped with a line
  each, and the project's own lessons are still committed. A lesson written in a worktree is committed in the
  project's main checkout.

### Which session made a commit

A git hook (`prepare-commit-msg`, installed by `claude_session_hook.py`) adds a `Claude-Session:` line naming the
session to every commit made in a Claude Code session. Every workspace repo carries the current version. New projects get it when they are created, and a nightly audit check reports a
repo without it. An empty commit message still aborts, as it does without the hook. The ten echo1 worktrees run no git
hooks, so their commits carry no such line. The line lets a later reader trace a change in the rules or the code back
to the session that made it.

## On a teammate's machine

A teammate has team-lib, the team repos and their own `~/.claude/`. They receive the shared core, the lens, the
team-lib catalog, the briefing and recall skills, the search script and the team-lib domains. They lack the personal
layer, the library catalog and any agent folder. Each missing file is an import Claude Code skips. The shared
scripts treat a missing agent folder as an empty memory: search covers only the project folders it is given, a
brief goes without the "Who I am" section, and workspace facts name the working folder's own `runtime/`.

## Where this falls short

- **Recall below 100%.** On the finished system, thread openers are applied in 22 of 24 runs at each model, mid-task asks in 20 of 24 (sonnet) and 19 of 24 (haiku), and briefed subagents in 16 of 16. The weakest shape was mid-thread asks: 22 of 48 before the system-level recall line, 39 of 48 now. The line reaches only sessions started by the workspace's launch commands, not a bare `claude` or a headless `claude -p` job. The gap is carried in the backlog item `my-lib/backlog/261201-recall-targets-below-100.md`.
- **Search misses.** In the latest eval, 4 of 13 misses were a search that ran without listing the lesson, and 2 were a lesson listed but not opened. Per-field rarity weighting lowered the number of queries whose best lesson ranks first (14 against 21 of 57 replayed queries) and raised the number that rank in the top 8. Over 236 replayed queries it trades 9 first places for 16 top-8 places. Agents open the lesson at about the same rate anywhere in the top 8, so the weighting stays. The search prints every result that scores at least 40% of the best one, never fewer than 5 or more than 25, which reaches the 10th to 17th places where missed lessons ranked in testing. A brief still carries the best 15. The project's own name is down-weighted. Every lesson has a plain summary, and every live lesson has an aka: line; only lessons already replaced by a rule or a skill lack one. Searching by meaning rather than shared words is planned with the database memory search.
- **Six items from the memory system's launch review stay open.**
  Small upkeep sessions under the 18-lesson limit still count as reads, because separating them needs a marker a session
  sets for itself. A session that crosses that limit on its second night keeps its first night's reads. Three fields
  in the debrief's opening report show a default value when their lookup fails. The commit hook has no uninstall
  command. The version check's own commits carry no `Co-Authored-By` line. Some shell writes pass the guard (listed
  above).
- **The memory census reports 8 findings in the newest code.** The census (`memory_census.py`)
  checks every lesson reader, value and writer. The writer gate flags a file write in the push-time version check, a
  tool that rewrites version lines and is not known to write lessons. A new test file for the guard is not yet on the
  census's list of reviewed readers. Six places in the debrief's peer search and in the guard skip a folder or file
  they cannot read, with no message, and are not yet judged.
- **Six live lessons have no `**Why:**` line.** The other 1,237 of the 1,243 live lessons have one, and a write may no
  longer remove it.
- **Built-in subagent types load no rules files,** and nothing depends on them. A standing rule sends work that needs the rules to a general-purpose subagent, which loads them, and the built-in types are used only for read-only lookups and page fetches.
- **A team repo's copy of the core can lag** after a rules change until the nightly rebuild's branch is merged, and then lacks the newest rules. An agent working there is told: the memory search prints one line when the repo's copy is older than the current core, and the copy's own rules carry the same check for machines without the search.
- **The listing budget.** The skills list has a fixed character budget. At the 200,000-token window the briefing skill fits with a few hundred characters to spare.
