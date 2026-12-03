---
template: plan
version: 0.7.12
summary: "AI workspace knowledge plan, built in three efforts done in order. Effort 1 (context loading, plus one writer and one flat schema for memory files) is built and in its close-out watch. Effort 2 makes Postgres 18 the record of memory behind the existing ws command, keeps every memory file, built from one template per kind, as the copy agents and every reader use, and adds search by meaning and links behind search_memory.py, a history of every change, dated facts and typed links. Effort 3 adds LinkML ontologies linked to memory, with Jaime accepting every term."
created: 2026-11-28
last_updated: 2026-12-02
maintainer: rowan-anicca
status: reviewed
---

# One knowledge layer for the AI workspace, built in three efforts

## Terms

- **Memory:** the records kept in a memory folder: recent events, lessons, current-state's sections, the session
  log and the dream journal, with their archives. Memories are data, and in database mode they live in Postgres. A
  memory folder also holds generated files (`MEMORY.md`, `MEMORY-archive.md`, `current-state.md`, `indexes/`,
  `seeded.yaml`) and backups; those are built from memories and are not memories themselves.
- **Lesson:** one kind of memory, the lasting topic file (`feedback_`, `project_`, `reference_`, `user_`, `process_`).
- **Central context:** everything an agent loads that is not memory: the rules files, identity, skills, context
  files and, in Effort 3, ontologies. Central context is definitions, and its record is git.

## The three efforts, and where each stands

The plan builds three things in order. Each is built, checked and closed before the next one switches anything over,
because each depends on the one before it.

| Effort | What it gives | Status |
|---|---|---|
| 1. Context everywhere | The right context per start | Built; close-out watch |
| 2. Memory in a database | Search, history, dates | Paused (12/02) |
| 3. Ontologies | Checked terms and rules | After Effort 2 |

- **Effort 1** gave every thread and subagent the rules, identity and memory it needs, on today's files. It also gave
  memory files one writer, one flat frontmatter layout and a read-history table. It closes after seven clean nightly
  audits and its last open workstreams.
- **Effort 2** makes Postgres the record of memory. `ws`, the workspace command, stays the only writer and gains a
  database behind it. Search learns to find a lesson by meaning and along its links, behind the command agents
  already use. Memory gains a history of every change, dates for when a fact held, and typed links.
- **Effort 3** adds ontologies: a checked file per domain that says what its things are and which rules hold, with
  memories linked to those terms.
- **Effort 2's first five steps (0 to 4) can run while Effort 1 finishes its watch.** They add a database beside the
  files and change nothing that Effort 1's checks measure. The cutover (step 5) waits until Effort 1 has closed.
- **Effort 2 is paused (Jaime, 12/02).** Standardizing the form of every file kind, then ontology and logic, come first:
  the memory corpus is about to change shape (the lesson template, workstream files as short cards), and building the
  database now would mean migrating it twice. The restructured order and layers are being drafted in session
  261128-ontology-tools-assessment-8. Effort 2's design below stays as the parked design.

## Effort 1 as built

Effort 1 loads context without start hooks. Threads load through `CLAUDE.md` files and `@` imports. Subagents load
through a brief that a skill writes. Lessons are found by search. The full design is the context-loading design
(https://prez.prgn.ai/pvragon/261128-context-loading-design).

| What | How it reaches a session |
|---|---|
| Shared rules, personal layer | `CLAUDE.md` chain and imports |
| The recall rule | Rules files; system prompt at launch |
| Identity | One `@` import for every start |
| "Who I am" | Output style; judging briefs |
| Domain catalogs | Imported by the rules files |
| A domain's key lessons | Generated file, imported per project |
| A project's lessons | `@memory/MEMORY.md` import |
| Rowan's index | Claude Code's memory, Rowan's homes |
| Any lesson | `search_memory.py`, then open the file |
| Subagent context | `brief-subagent` skill |

Effort 1 also changed how memory files are written and ranked:

| What | Built |
|---|---|
| One writer | `ws` (`team-lib/executions/ws.py`) |
| One set of checks | `memory_validate.py` |
| Write guard | Checks every lesson write |
| Write log | `runtime/state/memory-writes.jsonl` |
| Writer gate | Nightly; no writer outside `ws` |
| Read history | `runtime/state/memory-access.json` |
| Frontmatter | One flat layout |

- **`ws` is the workspace command:** the AI workspace's general command-line tool, whose subcommands name what they
  act on. Today it runs in files mode with `ws memory add`, `update`, `append`, `supersede` and `body`, and
  `ws validate`; the `memory_edit` library call combines several changes in one write. Each write takes a lock,
  re-reads the file, validates, and replaces it in one step, keeping every byte it did not change. Twelve program
  writers moved onto it, each with a test that a field it does not own survives.
- **Read history left the files.** Lesson files no longer change when they are read. A nightly fold reads every
  lesson read, edit and write from the session transcripts and updates one table, with the same two-strength rules
  the old read hook used. Eval runs no longer count as reads.
- **The frontmatter is flat.** Fields that sat only in a nested `metadata:` block moved to the top level; only `type`
  stays nested, for Claude Code's own template. Lessons carry no `version:`.
- **Agents may still edit lessons directly** with Edit, and create one with Write. The guard checks each such write
  and refuses only a problem the write adds. It refuses a Write over an existing lesson and a shell command that writes
  a lesson, because each can drop a concurrent `ws` write. Refusing direct Edits waits for Effort 2's cutover.

### Effort 2 work that Effort 1 already did

Commits are in team-lib unless marked "agents" (Rowan's memory
repo).

| Effort 2 item | Done | Commits |
|---|---|---|
| Step 1: one reader for lessons | All readers share one parse | 21a8c4c, 52c683e |
| Step 1: lessons readers disagreed on | Repaired | agents e1fde486a, 42a558b47 |
| Step 1: rules the import relies on | In the validator | 21a8c4c, c869dea, f7e9e78, 292b9c9 |
| Step 1: every lesson checked nightly | `flow.memory-valid` | 934e301 |
| Step 2: no lesson writer outside `ws` | Every program moved; gate traces targets | 8a5777b, 58cc462, 70641a7, 13e7b1c |
| Step 3: read history counts real use | Shell reads, renames; upkeep left out | 5f2fabb, 4093fdf |
| Step 5: guard refuses lost-write paths | Write over a lesson, shell writes | 5f6dd1f, 16126f8 |
| Commits: debrief commits only its own | Own work in its own commit; other sessions' live files left alone | 8693d7a, 5427b0c, 9ec05fe |
| Commits: worktree lessons on main | `project_memory.sh` | b1c9601 |
| Step 6: commits name their session | Hook in every workspace repo | 849a25c, c9f27c6 |

- **Step 1** still installs Postgres, writes the templates and rewrites every lesson to its template. The one reader,
  the repairs and the rules above are its starting point; the rules now also refuse an impossible date, a summary
  that is not text, workstream fields outside `project_` lessons, a write that removes a live lesson's `**Why:**`
  line and a write that adds a link to a missing lesson.
- **Step 2** still covers recent events and current-state; for lessons, the writer gate already fails on any program
  write outside `ws`.
- **Step 5** still turns the guard's check of direct Edits into a refusal. Write over an existing lesson and shell
  commands that write a lesson are already refused, because each can drop a concurrent `ws` write. Step 0's probe
  that a refusal leads the agent to `ws` still runs.
- **Step 6** can rely on the `Claude-Session:` line for commits made from 2026-12-02 on; older commits still need the
  session transcripts.

Effort 1 hands Effort 2 six things it must keep working:

- **The search.** `search_memory.py` ranks lessons for a task and prints each one's path and full summary. The recall
  rule runs it at the start of every task, and the brief skill and the recall eval call its `corpus()` and `rank()`
  functions directly. Both the command line and those two functions are the fixed seam.
- **`ws` and its checks.** Every program writes memory through `ws`, and `memory_validate.py` is the one set of
  checks. Effort 2 puts the database behind the same operations.
- **The read-history table and its fold.** `memory-access.json` holds each lesson's read count and strength, and
  `iter_access_events()` in `memory_access.py` yields one record per lesson read or write.
- **The lesson format.** One file per lesson, a `summary:` in the form "When you <situation>, <do this>, because
  <reason>", an `aka:` list of everyday words, `functions:` and `domains:` tags, a `**Why:**` line, and
  `promoted_to:` when the lesson became a tool's behaviour.
- **Two ways to reach a lesson.** The `MEMORY.md` index loads at the start of Rowan's sessions and lists lessons
  ranked by use and recency. Search finds any lesson on demand, cold ones included. Both stay as they are.
- **The standing recall eval.** `recall_eval.py` measures whether agents search, find, open and apply the right
  lesson. It is the yardstick for Effort 2's search.

## Effort 2: Memory moves into a database with search and history

**Paused (Jaime, 12/02).** This section is the parked design. Step 8 (templates for every file kind) moves to the
standardization effort that now comes first.

### What Effort 2 adds

Effort 2 makes each search find more, and gives memory a sense of time. It does not make an agent decide to search;
the rules and skills own that.

- **Search by meaning.** `search_memory.py` ranks by words, with `aka:` lists to widen them. A lesson phrased
  differently from the task is missed, even when the search runs. Effort 2 adds search by meaning and along the links
  between lessons.
- **When a fact stopped being true.** Nothing answers "what did we believe in August", and a replaced lesson is
  recorded three different ways today. Effort 2 adds a history of every change, one way to record a replacement, and
  dates for when a structured fact held.
- **Recent events as their own kind.** Short-term facts and residue are dated files that nothing treats differently
  from lessons, and two skills and a script still write them outside `ws`. Effort 2 makes them a separate kind of record, written
  only through `ws`, and records which lessons the dream wake drew from them.
- **current-state from records.** Its Blockers, Decisions and Notes sections live only in the file today. Effort 2
  gives them files of their own, written through `ws`, so the whole of current-state is generated.
- **A template for every memory kind.** Lessons, recent-event day files and current-state sections each get a
  template that fixes their fields, order and sections, and `ws` writes every file from it.
- **A template for every other file kind.** Briefs, handoffs, context files and every other kind the workspace writes
  get templates too, on the same renderer and validator.
- **A database record.** After the cutover, every write lands in Postgres first, inside a transaction, with the file
  written right after. The database keeps the history; the files stay what every reader reads.

### The design in brief

- **`ws` stays the one writer, in both modes.** Effort 2 adds commands for recent events and current-state, and a
  database behind every operation.
- **In database mode, Postgres 18 holds the record.** In files mode, the files hold it. Files mode stays a permanent
  choice, and it is the default for a new install and for teammates.
- **Every memory file follows a template for its kind.** A template fixes a kind's fields, their order, their
  formats and its body sections. Step 1 writes the templates for the memory kinds and rewrites every lesson once to
  match. From then on `ws` writes each lesson file from its fields in template order, in both modes. The database
  stores the fields as columns and the body as text, so exporting a lesson gives back its file exactly, and a lost
  field shows as a changed file.
- **Every reader keeps reading the files, in both modes.** `ws` writes the file right after each database write, so
  the files are always current. The index, current-state, the key-lesson files, the dream wake and agents read them as
  today. Only what files cannot do comes from the database: search by meaning and links, history and dated facts.
- **`search_memory.py` keeps its command line, its output and its one ranker.** Database search is built and judged
  in shadow, beside the live file search, until the cutover. `ws mode postgres` then switches database writes and
  database search on together, so search never reads a database that lags the files.
- **Read history stays where Effort 1 put it.** `memory-access.json`, written by the nightly fold, remains the one
  store of read counts in both modes; the database loads a copy for its queries.

### Memory tiers, and three questions about time

The memory architecture's tiers carry into the database unchanged.

| Tier | What it holds | Where it lives |
|---|---|---|
| T1, recent events | Day files, session log, dream journal | Database (record) |
| T2, lasting lessons | Lesson files | Database (record) |
| T3, situational knowledge | Skills, domain files, project lenses | Files in git |
| T4, always-on rules | Rules files, identity | Files in git |

- **T1 and T2 are different kinds of record.** A recent event is keyed by its date and its session, keeps today's
  form (a block per session in the day's file, a line per session in the session log, an entry per wake in the dream
  journal), and is only appended to or archived. A lesson is keyed by its file
  name, refined in place, and ranked by use. When the dream wake turns recent events into a lesson, a
  `consolidated_from` link on the lesson records which session blocks it came from.
- **T1 is not searched in Effort 2.** Recent events are read by date at cold start and by the dream wake, as today.
  Search covers lessons, the T2 tier.
- **T3 and T4 stay files.** They are definitions reviewed in git, with their own writers. Nothing that writes memory
  can write them, which is the architecture's rule that the tiers stay independent.
- **"When" is three separate questions:**

| Question | Answers it | Applies to |
|---|---|---|
| When did it happen? | Date and session keys | T1 |
| How reachable is it now? | Two-strength score | T2 ranking |
| Is it still true? | Valid time, history | Structured facts |

- **The three stay apart.** Ranking never uses validity. Search never hides a lesson for being cold; only a lesson
  marked replaced drops out of default results, as today.

### What stays the same

- **For agents:** the search command and its output, the recall rule, the brief skill, the `MEMORY.md` index at the
  same paths in the same format, the `@memory/MEMORY.md` imports, `ws` and its operations, and opening a lesson with
  the Read tool.
- **For lessons:** file names stay the lesson's ID, so the rules and context files that cite a lesson by name and the
  `[[links]]` in 858 lessons keep working. Every value survives the one-time rewrite to the lesson template; only
  field order and quoting change.
- **For readers:** every program that reads memory files keeps reading the files, in both modes.
- **For teammates:** team repos such as ridecare-main keep project memory as files in git, which the database reads
  one way. Team-lib and the public repo run files mode until step 7 ships the guides.
- **For ranking:** the two-strength score, the importance floor, the Hot, Critical, New and Cold bands, the birth
  grace and the pins keep their formulas and their inputs.

### The memory files stay accurate

The files are what every reader reads, so they must always match the record.

- **`ws` writes the file from the record, every time.** A lesson file is rendered from its fields in template order
  plus its body; a recent-event day file and a current-state section file are stored as their exact text. So the
  export is the file.
- **New data gets a place in the file.** Typed links, dated facts, the T1 session blocks and the current-state
  sections each have a defined form in the files (see "File forms for the new data"). So `ws mode files` loses
  nothing, and `ws mode postgres` can rebuild the database from the files.
- **Before the cutover, direct edits stay allowed.** The guard checks agents' direct Edit and Write on lessons and
  refuses only a problem the write adds. It never refuses a lesson for being out of template order; the nightly pass
  puts it back in order.
- **After the cutover, only `ws` writes memory files.** The guard switches from checking agents' direct Edit and Write
  on lessons to refusing them, and adds recent events and current-state. Its message names the `ws` command to use.
  Step 0 first probes that agents follow it, in auto mode and in the dream wake's mode.
- **One reconcile function handles any record file that differs from its last export.** Its scope is the memory
  record kinds only: lessons, recent-event day files, the session log, dream-journal entries and current-state
  section files. Generated files (the index, the key-lesson files, current-state itself) are outside it. It loads
  the difference as a proposed change and files a finding first, and only then restores the file from the record.
  `ws` and the nightly check both call it, so a hand edit, a shell write or a `git revert` is captured before it is
  repaired. In files mode, the same nightly pass puts a directly edited lesson back into template form through `ws`,
  keeping every value.
- **Writes held while the database is down carry the file's new hash,** so `ws` recognises them as its own when the
  database returns.

### Effort 2 is built in nine steps

0. **Probe the platform and measure today's search.** Test every channel Effort 2 relies on, in auto mode, in the
   dream wake's mode, at real sizes and from every kind of start. Run the recorded search replays and the recall eval
   against today's `search_memory.py` so the new search has a measured number to beat.
1. **Install Postgres, write the templates and rewrite the lessons.** Install Postgres 18 and pgvector from the Arch
   packages, hold them back from routine upgrades, and run them as a service. Write the memory schema in LinkML, with
   T1 and T2 as separate kinds, a template for each memory kind, and a file form for each new kind of data. Rewrite
   every lesson once to its template, and give the 110 lessons that record a replacement in a nonstandard `status:`
   the one encoding the database loads. This builds on the file-memory thread's repairs, which have landed. Before the
   renderer and validator are built, the file-kind inventory (step 8's planning pass) settles every kind they must
   serve.
2. **Finish `ws` in files mode.** Add commands for recent events and current-state. Move every writer of recent
   events and current-state onto them, including the skills and scripts that still write short-term files directly.
   The current-state renderer then only reads, and generates the whole file.
3. **Run the database beside the files.** Import every memory and export it back; the files must come back byte for
   byte. Start the history table, the read-history copy, the nightly backups and the weekly restore drill. Until the
   cutover the files stay the record, and a nightly import brings the database up to date with them.
4. **Build database search behind `search_memory.py`, in shadow.** First show that `corpus()` reading from Postgres
   gives the identical word ranking. Then add search by meaning (embeddings from a local model, stored with pgvector)
   and one step along each lesson's links, and merge the rankings. Live searches keep using the files; the database
   search runs beside them on recorded queries and is judged there.
5. **Switch the record to the database.** `ws mode postgres` makes Postgres the record: every write lands in the
   database first, then in the file, and live search moves to the database in the same switch. The guard starts
   refusing direct Edits (Write over a lesson and shell writes are refused already), the holding queue and the reconcile function start, and the lost-write check runs nightly.
   A rehearsed `ws mode files` switches back. This step waits until Effort 1 has closed.
6. **Add the rest of what Graphiti does.** Structured facts carry the dates they were true, and a new value closes
   the old one. Replaced lessons link to what replaced them. One person or company with several names links to one
   record. Sessions are recorded as the sources of what was learned in them. The dream wake summarises clusters of
   related lessons. Central context gets a memory of its own changes, so an agent knows that a rule said one thing,
   then changed on a given date, and why. The design for building memory from transcripts starts here.
7. **Write install guides for other people.** `ws setup` and guides for Windows, macOS and Linux in both modes,
   tested on a fresh Windows machine and a fresh Mac.
8. **Give every other file kind a template.** Its planning pass inventories the 138 `template:` names and merges them
   into a small set of kinds; it is read-only and finishes before step 1 builds the renderer and validator, so they fit
   every kind. Then each kind gets a template and its writers move onto the renderer. Rules files, skills and context
   files are templated before step 6 starts, because central context over time splits them by section. The other
   kinds are templated beside steps 2 to 7, and none of this holds up the cutover. With Effort 2 paused (12/02), this
   work moves to the standardization effort that now comes first.

### Each step's gate, and how it is undone

Every gate includes a planted fault that the check must catch. A step is done only when its gate's output is saved
beside the plan.

| Step | Passes when | Planted fault |
|---|---|---|
| 0 | Probes recorded | Broken setup |
| 1 | Readers unchanged | Swallowed field |
| 2 | Full render | Dropped section |
| 3 | Export = files | Dropped column |
| 4 | Parity, more found | Changed ranking |
| 5 | Lossless round trip | Dropped link |
| 6 | Dates answer right | Contradiction |
| 7 | Fresh installs | Missing prerequisite |
| 8 | Every kind templated | Wrong-kind file |

Each step is undone in one move. Steps 0 and 4 change nothing live. Steps 1 and 2 are git commits, reverted as such.
Step 3 is undone by turning the database off, step 5 by `ws mode files`, step 6 by switching its features off,
step 7 by not publishing the guides, and step 8 by reverting its commits.

### Effort 2 is done when two weeks pass with nothing lost

- Two weeks after the cutover pass with the lost-write check clean every night: every line in `ws`'s write log has
  its history row, and every history row has its log line.
- Every held write has loaded, and the reconcile function has nothing left to repair.
- The weekly restore drill passes every week.
- Search finds at least every lesson today's search finds, and more of the searched-but-missed cases, at a speed
  agents can afford at every task.
- Steps 6, 7 and 8 pass their gates.

### How Effort 2 is run

These practices come from what went wrong in Effort 1, where most rework traced to six causes.

- **Probe in the conditions of use.** Effort 1's probes showed that hooks fire, but not that they deliver at real
  size or in auto mode; both limits surfaced in live use and retired the hook design. Step 0 probes in auto mode, in
  the dream wake's mode, at real sizes, from every kind of start, and again after each Claude Code upgrade.
- **Measure the outcome before freezing the design.** Effort 1 measured recall only after building. Step 0 measures
  today's search first, and step 4 is judged on that number.
- **Treat the reader and writer inventory as a gate.** Effort 1's plan named four memory readers; there were 56
  readers and writers. Steps 3 and 5 regenerate the inventory by search and check every entry by running it, beside
  the nightly writer gate.
- **Give every check a planted fault, and freeze what it depends on.** Three Effort 1 bugs passed their self-checks
  and failed in live use. Each gate here must catch a planted fault. A gate that compares generated files holds the
  clock, the read-history table and the working folder fixed, because the index and current-state depend on all
  three.
- **Fit on one set, judge on another.** Any weight fitted from recorded queries is fitted on one half and judged on
  the other half plus live recall-eval runs.
- **Check the design against standing principles before each step:** no arbitrary caps, no manual policing, no
  settings workarounds for design gaps, a static `CLAUDE.md` chain, no start hooks for context, one implementation per
  capability, today's behaviour unchanged for anyone who does not opt in, and no command handed to Jaime to type.
- **New scope gets a planning pass first.** Scope added mid-build reopened finished work in Effort 1. Anything new
  goes through a short planning pass before it joins a step.
- **Keep sources and evidence in git.** Each eval run writes to its own folder, and the noise between repeated runs (up to 9 of 48) is stated beside every comparison.

### What Effort 2 leaves out

Effort 2 holds only what the database memory system needs in order to work (Jaime, 12/01). A defect in today's
file-based memory goes to the file-memory thread (session 261128-ontology-tools-assessment-7) and is fixed there,
even when Effort 2 finds it. Effort 2's steps then start from the repaired files.

| Left out | Where it goes |
|---|---|
| Fixes to today's file-based memory | File-memory thread |
| Memory built from transcripts | Backlog, first after Effort 2 |
| Searching recent events (T1) | Later, if needed |
| Team-repo memory in the database | Stays files |
| Echo1 | Out of scope |

## Effort 3: The workspace gains ontologies

### An ontology writes down what things are and which rules hold

- **A memory records what happened; an ontology records what things are.** For billing, that means what a contract,
  a charge or a claim is, which values are allowed, which rules hold, and which contract clause says so.
- **Each ontology is written in LinkML.** It is one YAML file of classes, fields, allowed values and rules. From it,
  LinkML generates the checks, the documentation, and the formal OWL and SHACL files that the checking tools test.
- **Sedgwick County's 2026 contract terms passed every check as LinkML data,** with each charge quoting its clause. A
  test file with an invented charge kind and an 837P billed per vehicle trip was refused, with both errors named.
- **LinkML is the only option that met every need at once.** It is plain text in git, and it holds meanings and
  rules as well as types. It still produces the formal checks, so nobody writes OWL by hand.
- **Each ontology covers one decision domain,** such as billing, scheduling or card valuation. It lives in that
  domain's folder.

### Effort 3 is built in five steps

1. **Teach the workspace tools ontology files.** Extend Effort 2's LinkML schema with the kinds of term: class,
   relation, allowed value and rule. The version gate, the index builder and the registry builder learn LinkML's
   metadata fields. This step passes when the three tools handle the Sedgwick schema correctly.
2. **Give each domain an ontology with automatic checks.** Each ontology sits in its domain folder with its data and
   examples. Every change runs the HermiT reasoner, which proves the ontology contradicts nothing, and SHACL, which
   checks the data against it. The workspace's own ontology comes first: jobs, domains and memory kinds.
3. **Link memories to terms.** Each memory names the terms it is about. Each term names the memories, documents or
   contract clauses that support it. A lesson that proves to hold becomes a rule, and the lesson points to the rule.
   A question such as "what do we know about Memorial's mileage" then returns the contract term, the rule and every
   lesson that touched it.
4. **Propose terms during work, and you accept them.** A session that meets a new term records it as a proposal with
   its source, and the debrief proposes any it missed. Proposals reach you on a prez page with comments. Nothing
   becomes a term until you accept it.
5. **Let the dream wake propose terms.** It clusters lessons that keep touching the same idea and proposes a term or
   rule for each cluster. It flags near-duplicate terms and synonyms, and has a second model family check each
   drafted term.

### Effort 3 is done when you accept most proposed terms for a month

- Over one month, you accept at least 70% of proposed terms, and your reasons for rejecting the rest improve how
  terms are captured.
- Every accepted change passes the reasoner and the SHACL checks.
- **RideCare billing is the first project ontology.** It is built in ridecare-main the next time RideCare work
  resumes, and it can start with the tools from the ontology trial, before Effort 3 finishes.

## Decisions already made

| Decision | Ruling |
|---|---|
| Build order | In order (11/29); Effort 2 paused (12/02) |
| Record | Memory in Postgres, definitions in git (11/29) |
| Memory mode | Files or database, permanent choice |
| `ws` | The workspace command; one writer (12/01) |
| Files-mode search | `search_memory.py`, permanent (12/01) |
| Search interface | Command line and `corpus()`, `rank()` |
| Memory files | Kept; every reader reads them |
| Templates | Every file kind, in Effort 2 (12/02) |
| Two surfaces | Start index and search, unchanged (12/01) |
| Direct lesson edits | Checked until cutover, then refused (12/01) |
| Lesson versions | None (12/01) |
| Read history | `memory-access.json`, both modes |
| Database search | Shadow until cutover, then live |
| Context loading | No start hooks; briefs and imports (12/01) |
| Cues | Frontmatter feeding search, never hooks (12/01) |
| This machine | Native Postgres 18.6, pgvector 0.8.7 |
| Template Postgres | Docker, native optional |
| Schema language | LinkML, from Effort 2 (11/29) |
| Team scope | Ontologies and central context |
| Embedding model | Best by research, confirmed locally |
| Term review | Jaime reviews every term |
| Graphiti | Capabilities rebuilt in Postgres (11/28) |
| Transcript capture | After Effort 2, first in line (12/01) |
| Memories in the database | All memory kinds, session log and journal included (12/01) |
| Central context over time | Read-only history in the database, step 6 (12/01) |
| Rollback | One command, rehearsed |
| Team-lib, public repo | Files mode by default |
| Echo1 | Out of scope |
| RideCare ontology | When RideCare work resumes |

## Risks to watch

- **A write made outside `ws` is lost.** The guard refuses the direct writes it can see after the cutover, the
  reconcile function captures any other change as a proposal before restoring the file, and the nightly lost-write
  check matches the write log against the history.
- **current-state loses its hand-written sections.** Step 2 gives them files of their own, and its gate plants a
  dropped section.
- **Search gets better on paper and slower in use.** Search runs at every task and takes under a second today. Loading
  an embedding model in every new process can take seconds. Step 0 measures it, and step 4 fails a search that
  misses the speed limit.
- **Search changes are hard to measure.** Repeated runs of an unchanged recall eval move by up to 9 of 48. Step 4 is
  judged on deterministic replays of recorded queries first, and on the eval only with four or more runs.
- **A system upgrade stops the database.** Arch moves Postgres to a new major version in a routine update, and the
  old data folder will not start under it. Step 1 holds the packages back, and a rehearsed runbook does each major
  upgrade on purpose.
- **The database fails.** Postgres starts at boot, writes wait in the holding queue, readers use the files, and the
  nightly backup and weekly restore drill protect the data.
- **A schema change breaks the data.** You read every change, and it is rehearsed on a restored copy first.
- **Breaking what already works.** Ranking, the dream cycle, current-state and the recall eval keep their code and
  read the same files in both modes.
- **Effort 3: building more ontology than we use.** Ontologies stay narrow, terms come only from real work, and you
  accept every one.

## Reference, Effort 1: context loading and memory writes

- **Design and build records.** The design page is https://prez.prgn.ai/pvragon/261128-context-loading-design. The
  decision record is `my-lib/runtime/deliverables/261201-hookless-loading-decisions.md`, and the build plan with its
  open workstreams is `my-lib/runtime/deliverables/261201-hookless-build-plan.md`. The memory changes are described in
  `my-lib/runtime/.tmp/261201-phase2/261201-for-effort2-what-changed.md`.
- **What closes Effort 1:** seven consecutive clean nightly audits, the hookless build plan's "Done when" (every start
  loads what it needs once, the standing recall eval meets its targets, the nightly audit runs clean), and the design
  page describing the system as built.
- **What Effort 1 retired:** the context assembler's hook modes (`assemble_context.py` is now shared helpers), the
  start hooks that loaded context, the level resolver, the lens injector and its lenses (moved into skills, domain
  files and rules), job inference, and the read hook (now a stub until older sessions end).
- **The retrospective** behind "How Effort 2 is run" is `my-lib/runtime/.tmp/261201-effort2-plan/effort1-retro.md`.

## Reference, Effort 2: memory in Postgres

### This is the substrate step the memory roadmap planned

The memory roadmap, `my-lib/backlog/260712-memory-system-framework.md`, splits the memory system into three layers.

- **Policy** (what stays warm and what fades) is built: the two-strength score, spaced reinforcement, the importance
  floor and the bounded index, computed from the read-history table.
- **Scheduler** (the nightly sleep) is built: the dream cycle, the deterministic linters, consolidation of
  short-term residue, meditation, the dream journal, lesson promotion and the findings wakes.
- **Substrate** (where facts live and how they are queried) is still markdown files, written by `ws` and ranked by
  `search_memory.py`. This plan delivers the substrate on Postgres.

The roadmap's correction stands: temporal validity (a fact stopped being true) and decay (a fact is true but hard to
reach) are different axes. The read-history table is the decay axis; the database adds validity beside it.

| Roadmap item | What it asked for | Step |
|---|---|---|
| G-1 | A substrate that beats grep | 3, 4 |
| G-2 | Writes into the new substrate | 3, 5 |
| G-3 | Policy ported onto it | Kept on the access table |
| G-4 | Query tool during sessions | 4 |
| G-5 | Shared memory across agents | 5 |
| G-6 | Database-backed consolidation | 6 |
| P-2 | Tune the policy constants | After 5 |
| Discovery vs orientation | Two surfaces, separate rules | Kept |
| Entity resolution | One entity, many names | 6 |
| Transcript ingestion | Memory built from transcripts | Backlog |

### Everything the memory system does today carries over

Readers keep reading files in both modes.

| Capability | Today | In database mode |
|---|---|---|
| Lesson search | `search_memory.py` over files | Same ranker; Postgres rows after cutover |
| Subagent briefs | `build_subagent_brief.py` | Same; via `corpus()`, `rank()` |
| Recall eval | Calls `corpus()`, `rank()` | Same |
| Recall rule | Rules files, launch prompt | Same |
| Domain key lessons | Generated from files | Same |
| Project lesson index | `@memory/MEMORY.md` | Same |
| Rowan's index | `MEMORY.md` via the alias | Same |
| current-state | Rendered plus hand-written | Rendered, read-only, from sections |
| Writes | `ws`, files mode | `ws`, database then file |
| Checks | `memory_validate.py` | Same; field rules from the schema |
| Write guard | Checks direct lesson edits | Refuses direct memory writes |
| Write log | `memory-writes.jsonl` | Same, matched to history nightly |
| Writer gate | Nightly, no writer outside `ws` | Same |
| Read history | Access table, nightly fold | Same; database holds a copy |
| Two-strength ranking | From the access table | Same |
| Bands, pins, birth grace | Rerank rules | Same |
| Workstream lifecycle | Fields, sweep through `ws` | Same |
| Short-term facts, residue | Dated files, two direct writers | T1 records through `ws` |
| Session log | File, debrief appends | T1 record through `ws` |
| Dream journal | Files | T1 records through `ws` |
| Central context | Files in git, git history | Same, plus its history in the database |
| Dream linters | `memory_self_check.py` | Same, plus reconcile on record files |
| Nightly audit | File and git checks | Same, plus database checks |
| `[[links]]` | Untyped, in the body | Same; also typed links |
| Replaced lessons | Three encodings | One encoding, two link types |
| Project memory | Project folders | Project scope, same folders |
| Team-repo memory | Files in git | Files; read from disk |

### What `search_memory.py` does, and how database mode keeps it

`search_memory.py` is the one memory search. Every capability below carries into database mode.

- **Input:** free text, plus optional `--function`, `--domain`, `--memory-dir` and `--top`. `--memory-dir` adds a
  project's lessons to Rowan's and never replaces them.
- **Words:** common words and task boilerplate are dropped, and each word is reduced to a simple stem.
- **Weight by rarity:** each word is weighted by how rare it is across memory, so a named tool or site outweighs a
  common word. A stem found in more than a quarter of memories is too common to rank on.
- **Weight by field:** a hit in the file name, summary or `aka:` list counts 3, in tags 2, and in the body 1, with the
  body capped so a long file does not win by length. Each field's weight is also scaled by how rare the word is in
  that field.
- **Coverage:** matching several distinct task words in the name or summary adds a bonus.
- **Length:** a long summary is scaled down slightly, so length alone does not match many words.
- **Job and domain:** they lift a score by 8% and 12%; they never outrank the task words.
- **Project name:** the current project's folder name is weighted no higher than the weakest other query word, and
  the output says so.
- **Replaced lessons** are left out.
- **Output:** each result's file path and full summary. The list keeps every result scoring at least 40% of the best,
  between 5 and 25 lines; `--top N` prints a fixed number, and briefs use 15. The "if no result fits, search again
  with the system's own name" line is always printed.
- **Ties** break by the ranking score, then by name, so the same inputs give the same order.
- **Rules freshness:** in a team repo, it prints a one-line notice when the repo's copy of the shared rules is behind.
- **Self-check:** `--self-check` covers ranking, the project-name damping, `--memory-dir` adding, and the freshness
  notice, each with a negative control.

In database mode, the command line, the flags, the output and the Python ranker stay identical. Behind them:

1. **One switch, in `corpus()`.** After the cutover, `corpus()` returns the same row dictionaries from Postgres that it
   builds from files today, including each lesson's read-history values; it reads each file's time with `stat()`, as
   today. `rank()` stays the one ranker for both modes. Before the cutover, the database path runs only in shadow
   replays. Briefs, the recall eval and the replay tool call the same two functions, so they change
   mode with it. The database adds no full-text column, because Postgres stems words differently.
2. **Folders outside the record are read from disk.** Rows load only from main checkouts. Every `--memory-dir`
   folder, a worktree's own memory and a team repo's memory are read from disk at query time, as today.
3. **Word parity first.** Step 4's first gate replays the recorded agent queries (274) and the recall-eval queries
   (57) in both modes and requires identical rankings. The replay holds the clock, the read-history table, the
   working folder and the memory folders fixed. A planted change to one field weight must break the match.
4. **Meaning.** Each lesson's summary, `aka:` list and body are embedded by a local model; long bodies are split into
   pieces first. A query is embedded the same way, and the nearest lessons are ranked.
5. **Links.** The best results pull in the lessons they link to, one step out, at a lower rank.
6. **Merging.** The three rankings merge by reciprocal rank: each lesson scores by its position in each list. The
   merge weights and the score cut are fitted on half of the recorded queries, by the same replay method that set
   today's 40% cut, and judged on the other half plus live recall-eval runs.
7. **The result paths are the memory files,** so agents open lessons exactly as today, and the fold records the read.
8. **Without the model or the database,** search falls back to the word ranking, then to the files-mode code, and says
   which it used.
9. **An MCP wrapper** offers the same search to sessions that prefer a tool. It is built and gated in step 4: a query
   through the wrapper returns the same list as the command.

Step 4 passes when, on the held-out half and four runs of the recall eval, the merged search finds every lesson
today's search finds, finds more of the searched-but-missed cases, and stays within the speed limit set in step 0.
Today's search takes about 0.8 seconds in a fresh process.

### File forms for the new data

Every new kind of data has a place in the files, so a database built from the files equals the one that wrote them.
Readers ignore keys they do not know.

| Data | Where in the files |
|---|---|
| Typed links | `links:` list in a lesson's frontmatter |
| Replaced lesson | `status: superseded`, `superseded_by:` |
| Became a tool's behaviour | `promoted_to:` (a path) |
| Retired target | `retired_target:` (a name) |
| Dated facts | `facts:` list in a lesson's frontmatter |
| Recent events | Day files, one block per session |
| current-state sections | `memory/state/<section>.md` |

- **Typed links** are entries of the form `{type, target}`, where the type is one of `about`, `same_as`,
  `consolidated_from` and, in Effort 3, `evidenced_by`. Today's `[[links]]` stay in the body and load as untyped links.
- **Replacements** use one encoding, and `status` alone decides whether a lesson is searched. `superseded_by:` names
  the lesson that replaced it. `promoted_to:` keeps its current meaning: the existing path whose behaviour the lesson
  became, whatever its status (`lesson_promotion.py` checks that the path exists). A target that is only a name, often
  a retired rule or lens, goes in `retired_target:`. Step 1 rewrites the 91 lessons with
  `status: superseded_by_<target>` (61 different values) and the 18 with `status: superseded-promoted`, checked on
  five random cases per batch, and changes the dream skill's nightly promotion line, which still writes
  `superseded-promoted`, in both copies. The one lesson with `status: superseded_in_part` stays active, with
  `superseded_by:` naming the lesson that replaced part of it. Step 6 loads `superseded_by:` as `supersedes` links and
  `promoted_to:` as `becomes` links.
- **Dated facts** are entries of the form `{subject, predicate, value, valid_from, valid_to, source}`, kept on the
  lesson or reference that states them. `ws fact set` checks every memory file for a current version of the same
  subject and predicate, closes it and adds the new one, in both modes. The nightly linter reports any overlap that
  reaches disk another way, so a files-mode memory always loads into the database.
- **The session log** (`session-log.md`, with `session-log-archive.md`) and **the dream journal**
  (`dream-journal/YYMMDD-<slug>.md`, archived to `dream-journal/_archive/`) keep today's form and are stored as their
  exact text, like the day files. The session log's lines and the journal's entries are rows derived from them.
- **Recent events** keep today's form: `short-term/YYMMDD-facts.md` and `YYMMDD-residue.md`, archived to
  `short-term/_archive/`. The day file itself is the record, stored as its exact text with its header; the session
  blocks under `## HH:MM — <session>` headings are rows derived from it. 21 of 347 day files do not follow the block
  form, and they are stored whole like the rest. `ws short-term add` creates the day file from its template when it
  is missing.
- **current-state sections** (Blockers, Recent Decisions, Notes) each get a file, changed only by `ws state`
  operations that add or drop one entry at a time (see "`ws` in database mode"). The renderer only reads: it builds
  `current-state.md` from the section files and the workstream fields.

### The data model

- **Records:** one table per kind: lessons (T2), recent-event files (T1: day files, the session log and dream-journal
  entries) with their blocks, lines and entries derived,
  current-state sections and dated facts, each with scope, status and provenance. A lesson row holds its fields as
  columns and its body as text, keyed by scope and file name. A day file or section file row holds the file's exact
  text, keyed by scope and file name; block rows are keyed by date, kind and session.
- **Columns from frontmatter.** Every field in the census gets a column: `summary`, `aka`, `functions`, `domains`,
  `type`, `status`, `superseded_by`, `promoted_to`, `importance`, `pin`, `created`, `last_updated`, `last_touched`, the
  workstream fields (`resolves_when`, `resume_via`, `close_signal`, `dormant_since`) and the current-state fields
  (`cs_section`, `cs_headline`), plus `retired_target`, `links` and `facts`. Rare fields go into one extra-fields
  column, rendered after the known fields in name order. Step 1's template review decides the leftovers from older
  formats (`version` on 371 lessons, `description` on 100, `status_source` on 408). `originSessionId` (on 334
  lessons) is kept, since it links a lesson to the session that wrote it.
- **The lesson template.** A lesson file is its frontmatter fields in the template's fixed order, one quoting style,
  `type` as the only field under `metadata:` (for Claude Code's own memory format), then the body. A date-only
  value stays date-only, and a date with a time is rendered in a form the ranking's date reader accepts
  (`2026-09-15T10:35:00Z`). The six YAML comments in
  lessons today, all about `close_signal`, move into a named body section. `ws` renders every lesson this way, so the
  file and the row cannot disagree, and the step 3 byte check fails if any field is dropped.
- **Body sections are checked only on new writes.** 818 lessons have no `**Why:**` line today. The template names the
  body's sections, and `ws` refuses only a write that removes or breaks one; existing lessons are not failed for a
  section they never had.
- **Links:** one table of typed links, loaded from `links:`, from `superseded_by:` and `promoted_to:`, and from the
  body's `[[links]]`, queried with recursive SQL.
- **Dated facts:** one table with a date-range column. Postgres 18 refuses two versions of one fact whose ranges
  overlap (`WITHOUT OVERLAPS`, with the `btree_gist` extension). An unknown start is stored as an open lower bound
  with a `start_known` flag set false; step 0 probes that this form behaves as intended, against the alternative of a
  unique constraint that skips unknown ranges. No date is invented for an existing memory.
- **History:** a trigger copies every changed row into a history table, from step 3 on. "What did this lesson say on a
  date" and "what changed since" are queries for any time after the import. For earlier dates, the answer comes from
  the file's git history. For the exact-text kinds (day files, the session log, journal entries, section files),
  history is recorded on the derived line, block and entry rows, not the whole file: the session log alone is about
  174 KB and changes at every debrief.
- **Read history:** `memory-access.json` stays the one store, written by the nightly fold in both modes. The database
  loads a copy into its own table, outside the history trigger, and computes scores from that copy only. A check
  confirms they equal `rerank_memory_index.memory_score` over the file. Events after the table's `folded_through` mark
  feed history queries ("what was read today"), never scores.
- **Embeddings:** one or more per lesson, each labelled with its model and version, so a model change re-embeds only
  what it covers.

### Templates and the schema

**A template exists for every file kind.** Jaime ruled on 12/01 that everything the workspace writes follows a
standard template: briefs, lessons, recent events, context files, handoffs and every other kind. Today the
`template:` field carries 138 different names across team-lib and my-lib, while the standards folder holds about six
template files, so most names label a file without defining it. A template fixes four things for its kind: the
frontmatter fields, their order and formats, which fields are required, and the body's sections.

- **Step 1 builds the mechanism and covers memory.** It defines the templates for lessons (one per type:
  feedback, project, reference, user and process), recent-event day files and current-state sections, and builds
  one renderer and one validator that work from any template.
- **Step 8 covers every other kind, inside Effort 2** (Jaime, 12/02). Its inventory of the 138 names comes before
  step 1's renderer and validator; central-context kinds are templated before step 6; the rest move onto the renderer
  beside steps 2 to 7. Briefs already come from one
  template (`brief-subagent`), which joins the same registry.
- **`ws validate` checks a file against the template its kind names,** so a file of another kind is never held to the
  lesson rules.

The LinkML memory schema defines the record kinds, field names, types, required fields, templates and file forms. A build step
generates a committed rules file from it, which `memory_validate.py` reads, so the guard, `ws` and the linter enforce
one definition without importing LinkML. The lists that change with the workspace stay in Python: the valid jobs
come from `functions.yaml`, and the valid domains from the domain folders. LinkML and its tools run in their own
environment, never in the system Python and never inside the guard.

The database tables are written by hand, because LinkML's SQL generator knows nothing of pgvector or
`WITHOUT OVERLAPS`; a test checks the tables against the schema. A schema change is a numbered SQL migration drafted
by a schema-diff tool (such as `pg-schema-diff`). You read each migration, and it is rehearsed on a copy restored from
the last backup before `ws migrate` applies it.

Effort 3 adds the ontology kind and its template.

### `ws` in database mode

`ws` keeps every operation it has, and the same validation, lock and write log. Effort 2 adds:

| Operation | What it does |
|---|---|
| `ws short-term add` | Adds a session block for the day |
| `ws short-term archive` | Moves a graduated day file |
| `ws log add`, `ws log archive` | Adds a line; rotates old lines out |
| `ws state archive` | Rotates old current-state entries |
| `ws journal add`, `ws journal archive` | Adds or archives a journal entry |
| `ws state add-decision`, `add-note` | Adds one entry |
| `ws state drop-note`, `clear-notes` | Removes entries |
| `ws state set-blockers` | Replaces the blockers list |
| `ws fact set` | Closes a fact, adds the new value |
| `ws link add` | Adds a typed link |
| `ws reconcile` | Captures, then restores, changed files |
| `ws import`, `ws export` | Files to database and back |
| `ws status`, `ws mode` | Health; switch modes |
| `ws migrate`, `ws setup` | Schema changes; install |

- **In database mode,** each operation writes the row inside a transaction, then writes the file, under the same lock.
  Field updates change only the fields named, so two writers changing different fields of one lesson never undo each
  other.
- **current-state entries change one at a time, inside the lock.** Each `ws state` operation re-reads the section,
  skips a duplicate, and applies today's prune, caps and pins in the same write, as `regen_current_state.py` does now.
  Two debriefs that finish together therefore both keep their notes.
- **`ws import` loads a diff.** It compares the files with the database and writes only changed rows, each with a
  write-log line, so the lost-write check and the history see every import. Before the cutover it runs nightly, after
  the nightly template pass; after a rollback, `ws mode postgres` uses it to load into the existing database, keeping
  the history.
- **Each write-log line names the mode it was written in.** A files-mode write has no history row of its own; it is
  paired with the import line that later loaded it.
- **Health shows where it is read.** `ws status` runs at the start of every `ws` command and in the nightly audit, and
  a problem becomes a finding that the everpresent pane shows. No start hook is used.

Writers of recent events and current-state that step 2 moves onto `ws`:

| Writer | Writes today | Through `ws` |
|---|---|---|
| Debrief helper A | Day's facts and residue | `ws short-term add` |
| Debrief, verify and promote | Appends to the day's facts | `ws short-term add` |
| Debrief preflight (`preflight.sh`) | Creates day-file stubs | `ws short-term add` |
| Dream skill (team-lib and my-lib copies) | Moves residue to the archive | `ws short-term archive` |
| Debrief helper B, renderer | current-state sections | `ws state` operations |
| Debrief helper C | Session-log line | `ws log add` |
| `new-game` skill | Session-log line | `ws log add` |
| `create-etsy-toolkit-product` skill and its wake protocol | Appends to a lesson, session-log line | `ws memory append`, `ws log add` |
| Rotation by hand | `session-log-archive.md`, `current-state-archive.md` | `ws log archive`, `ws state archive` |
| `dream_journal.py` write, decay | Journal entries, archive | `ws journal add`, `archive` |

The dream skill has two copies, declared divergent on purpose, in team-lib and in my-lib; step 2 moves both.

### The memory files, the reconcile function and the backups

- **The memory files** stay in today's folders with today's names: Rowan's lessons in `agents/rowan-anicca/memory/`,
  a project's in its own `memory/`. `project_memory.sh` already resolves a project's main checkout, so a lesson
  written in a worktree lands where the project's index is read.
- **Commits:** the debrief commits what its session wrote (the `ws` log, its own edits and the git-status net), and
  the nightly tick commits its own outputs.
- **The reconcile function** (`ws reconcile`) compares each record file (lessons, day files, the session log,
  dream-journal entries, section files) with the
  hash of its last export. A file that differs is first loaded as a proposed change, with a finding naming the file
  and the difference; only then is it restored from the record. `ws` calls the same function before it rewrites a
  file, and the nightly check calls it for every record file. A planted shell edit, a planted `git revert` and a
  planted queued write each test it, and a planted change to `MEMORY.md` must be left alone.
- **While the database is down:** `ws` writes the file at once and holds the write in a local queue, with the file's
  new hash. When the database returns, one loader drains the queue in order, and the reconcile function recognises
  those files by their hash as `ws`'s own.
- **The lost-write check:** every night, each database-mode line of `ws`'s write log must have its history row, each
  files-mode line its import line, and each history row its log line. Planted faults: a deleted history row, a
  dropped queue entry, and a files-mode write made during a rehearsed rollback.
- **The nightly table dump:** the history, links and facts tables are dumped as sorted text files to the same private
  repo, so a diff shows which rows changed.
- **The local backup:** a nightly `pg_dump` of the whole database to a git-ignored folder, kept for 30 days.
- **The restore drill:** once a week, the dream cycle restores the last backup into a scratch database and compares it
  with the live one. A failed drill is a critical finding.

The options considered for backing up the database through GitHub:

| Option | What it stores | Shows changes as |
|---|---|---|
| Memory files (chosen) | One file per memory | Per-lesson diffs |
| Table dump (chosen) | Sorted rows per table | Per-row diffs |
| Continuous change-log archive | Physical change log | Not readable |
| Logical change stream | Row changes as JSON | Per-change records |
| Dolt or Doltgres | A versioned database | Database diffs |
| Neon | A hosted database | Branch comparisons |

- **The continuous change-log archive** (pgBackRest or WAL-G) stores Postgres's write-ahead log: byte changes to data
  pages, kept so a crash or restore can replay them to any second. It is built for recovery, not reading.
- **The logical change stream** is Postgres's readable view of the same log: logical decoding, with a plugin such as
  `wal2json`, turns each change into a row-level insert, update or delete. It is how replication tools and audit
  pipelines see changes. For one machine, the history table gives the same answers with less machinery.
- **Dolt and Doltgres** version the database itself, like git. Doltgres reached 1.0 in August 2026, had a data-loss
  post-mortem, and has no confirmed pgvector support; it is worth revisiting in 2027.
- **Neon** handles backups and branching on its servers, and needs the network for every read. It is the path if
  someone else comes to share this memory: `ws` points at it by changing its database address.

### The database is protected and private

- **It starts by itself.** On this machine Postgres is the native Arch package, run as a systemd service that starts
  at boot. A Docker install uses a restart policy.
- **Routine upgrades cannot stop it.** Step 1 adds `postgresql`, `postgresql-libs` and `pgvector` to pacman's
  `IgnorePkg` list, after checking that holding them back blocks no other package. A major-version upgrade follows a
  runbook (`pg_upgrade`, then pgvector rebuilt), rehearsed first on the restore drill's copy.
- **Security:** Postgres listens on its local socket only (`listen_addresses` empty), and the health check fails if
  any network port answers. Connections use the operating system's user (peer authentication), so no password is
  stored. The nightly backup goes to a git-ignored folder.
- **Install on this machine:** Rowan runs the install, the database setup and the service. The Python database driver
  is the Arch package `python-psycopg`, because `ws`, the search, the brief builder and the guard all run on the system
  Python. LinkML runs only in the template build step, in its own environment. If auto mode blocks a step, Rowan asks
  you to switch auto mode off while it runs.

### Files mode and database mode are both permanent choices

| Capability | Files mode | Database mode |
|---|---|---|
| Memory record | Typed files in git | Postgres |
| Writes | `ws`, validated | `ws`, validated |
| Memory files | The record | Rendered copy, committed |
| Readers | Files | Files |
| Install | Nothing extra | Postgres with pgvector |
| Search | Words (`search_memory.py`) | Words, meaning, links |
| Templates | Enforced by `ws` | Enforced by `ws` |
| Time questions | Git history | History table, dated facts |
| Ontology checks | Yes | Yes |

- **`ws` is the one interface in both modes.** Skills, the debrief and the dream wake call `ws` and never need to know
  the mode.
- **Switching is one command, either way.** `ws mode files` drains the holding queue, runs the reconcile function, and
  stops writing the database; the files already hold everything, in the file forms above. `ws mode postgres` loads
  the files into the existing database as a diff with `ws import`, keeping the history, and passes the round-trip
  check.
- **Both modes run in every test.** Each merge to team-lib runs the memory test suites and the clean-container install
  in both modes.

### Teammates and the public repo keep today's behaviour

- **Files mode is the default everywhere.** Only this machine sets database mode, in its own configuration.
- **New code is new modules.** The Postgres layer, the import and the export are new files behind `ws`. Existing
  readers keep their files-mode code.
- **Built on a team-lib branch** (`feat/knowledge-layer`), merged one step at a time. Each merge first passes the
  memory test suites in both modes, a fresh clone installed in a clean container, and a git tag on main beforehand.
- **The public repository waits for step 7.** The publisher's exclude list keeps the new modules out until then.
- **Personal pieces stay personal.** This machine's database settings and Rowan's memory paths are installed by
  `ws setup` on this machine only.

### Step details

- **Step 0, probes and baseline.** Probes, each with a negative control, in auto mode with Sonnet and Haiku, and in
  the dream wake's mode (`claude -p` from cron with `--dangerously-skip-permissions`):
  - `ws` and `psql` through Bash under the auto-mode classifier;
  - `sudo -n` for the install, the service and the `IgnorePkg` change;
  - `python-psycopg` imported by the system Python from `ws`, the search and the guard, and LinkML in its own
    environment for the template build;
  - the guard's refusal leads the agent to `ws`, not to a shell write around it, in both modes of use;
  - how much of `MEMORY.md` Claude Code loads, and at what size it stops;
  - the embedding candidates' speed on this machine's CPU: the whole corpus, one query, and one query in a fresh
    process including loading the model. If a fresh process misses the speed limit, step 0 decides between a model
    that loads fast and a resident embedding service with its own boot unit and health check, through a planning pass;
  - Postgres 18's `WITHOUT OVERLAPS` with an open lower bound, and the unique-constraint alternative;
  - the schema-diff tool on one change;
  - the cost of any model helper run with `claude -p` inside the workspace, where each call loads about 26,000 tokens
    of rules.

  Baseline: deterministic replays of the recorded queries (274 agent queries, 57 recall-eval queries, the 35 repeat
  misses, the 15 August questions) against the current `search_memory.py`, and `recall_eval.py` four runs per arm,
  scored by cell: not searched, searched and missed, found and not opened, opened and applied. The query sets are split
  in half here, once, for fitting and judging. Today's search speed in a fresh process is recorded as the limit's base.
- **Step 1, install, templates and file fixes.** Install, `initdb`, the service, `IgnorePkg`, peer authentication and
  the socket-only check. The LinkML schema covers every census field, the record kinds, the memory templates and the
  file forms; the generated rules file feeds `memory_validate.py`, whose self-check still passes. `ws` learns to
  render a lesson from its template. Step 1 builds on the file-memory thread's repairs, which have landed. All six
  frontmatter readers now use one parse function in `memory_validate.py` (team-lib `21a8c4c`). It rejects duplicate
  keys, nested blocks, list items that are not text, fields hidden in another field's value, and a workstream status
  outside `project_` lessons. The 21 lessons on which the old readers disagreed are repaired (agents `e1fde486a`).
  The 8 lessons that carried a workstream status
  outside `project_` lost it (agents `42a558b47`). The 109 lessons with no `aka:` list are all superseded, and the
  validator exempts superseded lessons.
  - **The rewrite.** Every lesson is rewritten once to its template by `ws`. A per-file test compares the one parse
    function's view of the lesson before and after, and fails on any difference. Five random cases are checked before
    each batch.
  - **Commits, one per kind of change:** template order and quoting; comments moved into the body; the 110 replacement
    statuses normalised (91 `superseded_by_<target>`, 18 `superseded-promoted`, 1 `superseded_in_part`); leftover
    fields the template review drops. Pending memory changes from other sessions are committed first. Since the
    memory lock does not stop an agent's direct edit, each staged file's parsed view is compared with the committed
    version's just before each commit, and any file whose values changed is left out of that commit.
  - **The dream skill** changes its promotion line in both copies.
  - **Gate:** every lesson renders from its fields to its exact file, and a planted reordered field fails. At a fixed
    clock, `MEMORY.md`, current-state, the key-lesson files and the word ranking of every replay query come out
    identical before and after the rewrite, and a planted field swallowed into another field's text fails it.
- **Step 2, finish `ws` in files mode.** `ws short-term add` and `archive`, `ws log add`, `ws journal add` and
  `archive`, the `ws state` operations, the section files, the read-only renderer, and every writer in the table
  above moved. The guard and the writer gate cover every memory record kind, not only lessons. Gate: the renderer
  generates current-state entirely and matches today's file at a fixed date; a planted dropped section fails; two
  `ws state add-note` calls run at the same moment both survive, and so do two `ws log add` calls; the writer gate,
  regenerated by search, finds no direct writer of any memory record file; the memory test suites pass.
- **Step 3, database beside the files.** The diff import with its log lines, run nightly; the export; the history
  trigger; the read-history copy; the nightly table dump and backup; and the restore drill. Gate: every exported file
  equals its source byte for byte, and a planted dropped column fails it; database scores equal `memory_score` over
  the access table; a nightly import writes one log line per changed row; the inventory, regenerated by search, shows
  every reader still served; a restore from backup and a migration rolled back each pass and fail as designed.
- **Step 4, search, in shadow.** As described in "What `search_memory.py` does"; live searches stay on files. Gate:
  word ranking identical in both modes on every replay query with inputs fixed; the merged search, on the held-out half and four recall-eval runs, finds every
  lesson today's finds and more of the searched-but-missed cases; speed within the limit in a fresh process; the MCP
  wrapper returns the command's list.
- **Step 5, cutover.** After Effort 1 closes. `ws mode postgres` turns on database writes and database search
  together, the guard refusing direct writes to lessons, recent events and current-state sections, the holding queue,
  the reconcile function and the lost-write check. Gate: a round trip from database to files to a fresh database gives
  an identical database, and a planted dropped link fails it; a rehearsed `ws mode files` on a copy leaves every
  memory file byte-identical, and a planted undrained queued write fails it; a rehearsed rollback, one lesson edit in
  files mode and a return show that edit in the history; each failure test passes and fails as designed: the
  database down during a write, a hand edit, a shell edit, a `git revert`; then two weeks with the lost-write check
  clean.
- **Step 6, history and Graphiti's capabilities.** `ws fact set` and dated facts, contradiction closing,
  `supersedes` and `becomes` links from the replacement fields, `same_as` links and synonyms for people and
  organizations, sessions as sources, dream-wake cluster summaries, and central context over time (see "Central context
  over time"), after its planning pass. Gate: point-in-time queries return the expected answer on a set of test facts;
  a contradicting write closes the old version and links the two; a round trip through `ws mode files` and back keeps
  every link and end date; "what did rule X say on date D, and what changed it" returns the right version and its
  source for a set of test rules, and a planted out-of-order commit date fails it.
- **Step 7, template and install guides.** `ws setup`, the empty schema, and guides for Windows (Docker Desktop, or the
  native installer with pgvector), macOS (Postgres.app, Homebrew or Docker Desktop) and Linux (distribution packages).
  Gate: a fresh Windows machine and a fresh Mac each install both modes and write a first memory from the guides alone.
- **Step 8, templates for every other file kind.** Three parts, each tied to the step that needs it.
  - **Inventory, before step 1's renderer and validator.** A read-only planning pass over the 138 `template:` names in
    team-lib and my-lib settles which names are one kind, each kind's fields, order, required fields and body
    sections, where its frontmatter sits (a `---` block, a Python `# ---` comment block, LinkML `annotations:`), and
    which programs and skills write it. It also settles boundaries the validator draws today, such as `handoff_`
    counting as a lesson prefix. Step 1 builds the renderer and validator to serve every kind it names.
  - **Central-context kinds, before step 6.** Rules files, skills and context files get their templates first, so
    their sections keep stable names when step 6 starts versioning central context by section.
  - **Every other kind, beside steps 2 to 7.** Each kind gets its template in the registry, and its writers move onto
    the shared renderer, one commit per kind. Every reader of the changed frontmatter (the registry and index
    builders, the version gate, find-skill) is checked by running it. Gate: every `template:` name in
  team-lib and my-lib maps to a defined template; `ws validate` checks each file against its own kind's template; a
  planted file checked against another kind's template fails, and so does a planted writer that skips the renderer.

### Graphiti's capabilities, rebuilt in Postgres

| Graphiti does | We build | Step |
|---|---|---|
| Two time axes | History table plus dated facts | 3, 6 |
| Close a contradicted fact | Close the old version on write | 6 |
| One entity, many names | `same_as` links, synonyms | 6 |
| Hybrid search | Words, meaning, links, merged | 4 |
| Community summaries | Dream-wake cluster records | 6 |
| Episodes | Sessions as sources | 6 |
| Facts change over time | Central context over time | 6 |
| Tool server | MCP wrapper for search | 4 |
| Memory from conversations | Proposals from transcripts | Backlog |

- **Contradiction.** When `ws fact set` writes a fact whose subject and predicate match a current fact with a
  different value, it closes the old version's valid time and links the two. For prose lessons, the dream wake finds
  conflicting pairs and proposes a `superseded_by:` for Jaime.
- **Entity resolution.** A person or organization record lists its names ("David", "David Roberts", "DR"). The dream
  wake proposes `same_as` links where names and meanings nearly match.
- **Memory from conversations** is the backlog item `my-lib/backlog/261201-automatic-memory-from-transcripts.md`: a
  model reads each session's transcript and proposes lessons, dated facts and links through `ws`, accepted before
  they count. Its design starts in step 6.

### Central context over time

The goal is a temporally accurate memory of central context: an agent can know that rule X said one thing, that a
change on date Y turned it into X′, and what caused the change. Memory and, in Effort 3, ontology combine to give that
answer.

- **Git stays the record.** Every change to central context is already a commit with a date, an author, a message
  and, for agent work, a `Claude-Session` trailer naming the session that made it. Nothing is written to central
  context through the database.
- **The database keeps a read-only copy of its history.** Each night it loads the new commits for the central-context
  folders (the rules source, identity, skills, context files, and ontologies from Effort 3). For each changed file it
  stores the version's date, commit, message, session and text.
- **Versions are kept per section, not only per file.** A rules file holds many rules, so each version is also split
  by heading, and "rule X" is the section that states it. In Effort 3, an ontology term or rule has its own ID, and its
  versions are tracked at that level.
- **Each change links to its cause.** A version links to the session that made it, and through it to that
  session's memories. The `Claude-Session` commit trailer was on only 12 to 18% of commits from 11/01 to 12/01, so
  for those the link comes mainly from the session transcripts, which record each `git commit` a session ran. Since
  2026-12-02 a git hook adds the trailer to every commit made in a session, in every workspace repo (team-lib
  849a25c), so newer commits carry it. A lesson's `promoted_to:` links to the version where it became a rule, and a ruling recorded as a
  memory links to the change it ordered.
- **Agents ask it with its own query.** "What did the rule say on 1 August" and "when and why did it change" are
  history queries over central context, beside the memory history. Central-context versions are kept out of
  `search_memory.py`'s rows, so lesson ranking keeps its parity; when search shows them, they come in a separate result
  block, each marked with the dates it held.
- **It gets a planning pass in step 6** before it is built, since it is new scope: which folders count, how sections
  are named stably across renames, how far back the first load goes, and how transcripts are matched to commits. Its
  gate is checked on a random sample of real rule changes.

### Claude Code and platform behaviours the plan relies on

| Behaviour | Result |
|---|---|
| Agent subagents see MCP tools | Yes |
| `claude -p` with project settings only | No user-level MCP servers |
| Memory writes use the Write tool | Yes; hooks see them |
| Hook context over about 10,000 characters | Cut to a short preview |
| A hook rewriting an Agent brief, auto mode | Refused |
| `CLAUDE.md` content | Delivered as a user message |
| A skill fires | Only when its description matches the task |
| Explore, Plan, web-fetch subagents | Load no `CLAUDE.md` |
| `--setting-sources project,local` | Drops user skills |
| `claude -p` inside the workspace | About 26,000 tokens of rules per call |
| SubagentStart hook input | No prompt text |
| Subagents and the parent | Share one session ID |
| Restoring a file's modified time | Disables the stale-write check |
| Live sessions and hook scripts | Hooks fixed at session start |
| System Python | 3.14, managed by the OS; use Arch packages |

Step 0 re-probes every row Effort 2 uses, and again after each Claude Code upgrade.

## Reference, Effort 3: ontologies

### Memory records link to the ontology terms they use

#### Each kind of knowledge has its own record

- **A memory record** is dated experience with its Why: a recent event, a lesson, a workstream, a reference, a
  person, a ruling. It can be superseded, and lessons are ranked by use.
- **An ontology term** is a class, a relation, a controlled value or a rule. A charge kind is a term, and so is "an
  837P is only for each client's transport". A term has a definition, a source and an acceptance by Jaime.

#### Three typed links connect memories and terms

- **`about`:** every memory names the terms it concerns. The lesson "Memorial's contract has no included miles" is
  about the term Contract (Memorial) and the term Included miles.
- **`evidenced_by`:** every term and rule names the memories, documents or contract clauses that support it.
- **`becomes`:** a lesson that proves to hold turns into a rule. The memory stays, marked superseded, pointing to the
  rule.

With those links, "what do we know about Memorial's mileage" returns the contract term, the rule, and every lesson
that touched it, each with its date.

### Every project gets its own memory and its own ontology

| Scope | Memory (Postgres) | Definitions (git) |
|---|---|---|
| Core | Agent's memories | Workspace ontology |
| Team | None | Ontologies, central context |
| Project | Project memories | Project ontology |

Core files live in the agents repo and my-lib, team files in team-lib, and project files in the project's own repo.

- **Core** is an agent's cross-project experience, plus the workspace's own ontology: functions, domains, memory kinds
  and the meta-schema itself.
- **Team** holds ontologies more than one project uses: billing and claims concepts, people and organizations,
  mappings to standard code sets such as FHIR and X12. It holds no lessons.
- **Project** holds what is true only there. RideCare's billing ontology lives in ridecare-main; Deckwright's card
  ontology lives in deckwright.

Scope comes from where a record belongs: a project's lessons go to that project's `memory/` folder, and core lessons
to the agent's. An ontology lives in its domain's context folder (`context/domains/<domain>/ontology/`), in the
project or in team-lib, so its domain is known without a tag and the domain's generated `index.md` lists it. Team
repositories shared with other people keep their project memory as files, which the database reads one way. A project
ontology imports the universal ones it uses, and a project term moves to team scope when a second project needs it.

The database holds only a read-only index of terms, loaded from the ontology files in git, so terms stay
definitions under git review. Sessions find ontology terms the way they find lessons: through the domain catalog and the domain's `index.md` that
the rules files already import, and through search, which covers terms once they exist.

#### Ontology joins the existing promotion paths

A lesson that proves to hold moves to one of these homes. Ontology is the new one, for knowledge that is structured.

| The lesson is | It moves to |
|---|---|
| A method | A skill, or a directive that orchestrates skills |
| About one tool, skill or domain | That tool, skill or domain (automatic) |
| Prose true about a domain | A domain context file |
| A term, a value or a rule | The domain's ontology |
| A rule for one project | The project lens (Jaime approves) |
| A rule for every project | The shared core (Jaime approves) |

Domain context files and skills cite ontology terms by ID instead of restating them. When a context file and a term
disagree, the term is the definition, and the nightly lint reports the file.

### Ontologies grow as work happens, the way memories do

#### Terms enter as proposals with a source

- **During work,** the session that meets a new term or rule records it through `ws` as `proposed` (subagents return
  it to their parent instead), with the clause, file or conversation it came from.
- **At the debrief,** the session's lessons are written as today. Term candidates the session used but never recorded
  are proposed alongside them.
- **At bootstrap,** a project's first ontology is drafted from what already exists: LinkML's schema-automator infers
  terms from the project's data, and existing specifications such as RideCare's `fields.py` convert directly.

#### Jaime accepts terms; tools check them

- **Jaime reviews and accepts** every term and rule, in every scope, client business terms included. Proposals
  arrive on a prez page with comments.
- **The dream wake** clusters lessons that keep touching the same idea and proposes a term or rule for them. It flags
  near-duplicate terms and synonyms, and checks drafted terms with a second model family, whose disagreements mark
  likely errors.
- **The checks** run on every accepted change: HermiT proves the ontology consistent, and SHACL validates the records
  against it.

#### Ontology files: one folder per domain, with frontmatter

```
context/domains/billing/
  index.md                    generated; lists the ontology
  ontology/
    billing.linkml.yaml       the schema: concepts, relations, controlled values, rules
    data/sedgwick-2026.yaml   curated facts, one file per contract, each with its source clause
    examples/sedgwick.yaml    decision-table rows that run as tests
    generated/                docs, JSON Schema, OWL, SHACL; rebuilt by CI, never edited
```

- **The schema file** is LinkML YAML. Concepts are classes, properties and relations are slots, controlled values are
  enums with short codes (`EDI_837P`) and a readable description, and rules are LinkML rules. It imports the
  universal ontologies it uses from team-lib.
- **Frontmatter discipline holds, mapped into LinkML.** LinkML rejects unknown top-level keys, so the schema carries
  LinkML's own `id`, `title`, `description`, `version`, `created_on`, `last_updated_on` and `status`, and our
  remaining fields (`template: ontology`, `summary`, `maintainer`) under its `annotations:` block, which validates.
- **Data and example files** carry the same fields in a `meta:` block that the meta-schema defines.
- **`ws validate` requires them,** and the index and registry builders read them, so an ontology appears in its
  domain's `index.md` like every other file.

#### Narrow ontologies, per decision domain

A universal ontology of everything fails, because meaning depends on the decision being made. Each ontology covers
one decision domain (billing, scheduling, card valuation), and universal ontologies hold only what several domains
share.

## The evidence behind the plan

- **Independent review against the live code** (12/01): `my-lib/runtime/.tmp/261201-effort2-plan/ponytail-review-v07-1.md`
  to `-4.md`.
- **The memory reader and writer inventory** (12/01) found 56 readers and writers of memory files, eleven of them
  editing lesson files in place. Effort 1 then moved every program writer onto `ws`.
  `my-lib/runtime/.tmp/261201-effort2-plan/readers-writers.md`;
  `my-lib/runtime/.tmp/261201-phase2/261201-for-effort2-what-changed.md`.
- **The Effort 1 retrospective** (12/01) traced Effort 1's rework to probes run outside the conditions of use,
  recall measured after the design, missed readers, checks that could not fail, scope added mid-build, and standing
  principles not checked at design time. `my-lib/runtime/.tmp/261201-effort2-plan/effort1-retro.md`.
- **The recall eval** (12/01) found that most misses are searches never run, that a search that runs usually finds the
  lesson, and that every agent that opened a lesson applied it. `my-lib/runtime/.tmp/261201-recall-eval/RESULTS.md`.
- **The memory audit** (11/28) found 16 broken YAML frontmatters, 72 missing summaries, a symlink loop and 89 files
  with no creation date. A validated write path prevents all of these.
- **The ontology assessment** recommended LinkML compiled to Postgres, JSON Schema, OWL and SHACL, and tested that
  chain on the Sedgwick contract: every check passed and caught its planted error.
- **The database research** found Postgres the only candidate built for many concurrent writers, with temporal
  constraints native in PG18, pgvector for vectors, and the widest use among agent-memory systems.
- **Supersession is the open problem StateMemBench (arXiv 2608.19652) measured:** most memory systems return a
  replaced fact. Valid-time columns and `supersedes` links record each replacement explicitly.

## Sources

- [Context-loading design](https://prez.prgn.ai/pvragon/261128-context-loading-design)
- [Memory audit, draft v0.2](https://prez.prgn.ai/drafts/261128-memory-system-audit)
- [Ontology assessment, draft v0.3](https://prez.prgn.ai/drafts/261128-ontology-documentation-assessment)
- [Project foundation plan, v0.4](https://prez.prgn.ai/drafts/261126-project-foundation-plan)
- Hookless loading decisions and build plan: `my-lib/runtime/deliverables/261201-hookless-loading-decisions.md`,
  `my-lib/runtime/deliverables/261201-hookless-build-plan.md`
- Memory system roadmap: `my-lib/backlog/260712-memory-system-framework.md`
- Memory architecture (tiers): `agents/rowan-anicca/memory/project_memory-architecture-layers.md`
- Recall baseline: `my-lib/backlog/260808-recall-failure-baseline.md`
- Transcript capture backlog item: `my-lib/backlog/261201-automatic-memory-from-transcripts.md`
- [PostgreSQL 18 release](https://postgresql.org/about/news/postgresql-18-released-3142/)
- [PG18 temporal constraints](https://neon.com/postgresql/18/temporal-constraints)
- [PostgreSQL logical decoding](https://www.postgresql.org/docs/current/logicaldecoding.html)
- [Doltgres 1.0](https://dolthub.com/blog/2026-08-06-doltgres-1-0/)
- [StateMemBench](https://arxiv.org/abs/2608.19652)
- [LinkML generators](https://linkml.io/linkml/generators/index.html)
