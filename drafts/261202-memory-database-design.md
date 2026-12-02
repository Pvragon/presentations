---
template: plan
version: 0.1.0
summary: "How the AI workspace's memory works once Postgres holds it: what the database adds (search by meaning, a history of every change, dated facts, central context over time, typed links), what the ws workspace command is and does, what is stored where, the templates every memory file follows, and how writing, reading, search, time, file sync, modes and protection work. The design companion to the knowledge-layer plan."
created: 2026-12-02
last_updated: 2026-12-02
maintainer: rowan-anicca
status: draft
---

# How memory works in the database

An agent in the ai-workspace learns from its work and keeps what it learns as memory: lessons, recent events, a
session log, a dream journal and the sections of a current-state page. In this design those memories live in a
Postgres database, which answers questions about meaning, time and connections that files cannot, while the files
stay what every reader reads. The order in which the parts are built, and the checks each step must pass, are in the knowledge-layer plan
(https://prez.prgn.ai/drafts/261128-knowledge-layer-plan). How an agent gets its starting context is in the
context-loading design (https://prez.prgn.ai/pvragon/261128-context-loading-design).

## Design summary

- **Memories are data, and the database holds them.** Every memory is a row in Postgres, and every memory is also a
  file in its memory folder. The files are what agents and every other reader read.
- **`ws` is the only writer, in both modes.** `ws`, the workspace command, writes the database row and the file
  together, checks every write and logs it.
- **The database adds what files cannot give:** search by meaning, a history of every change, facts with the dates
  they held, typed links between memories, and a history of the workspace's own rules.
- **Files mode stays a permanent choice.** A machine can keep memory in files only. Switching either way is one
  command, and it loses nothing.

## Glossary

- **Memory:** a record kept in a memory folder. There are five kinds of memory: lessons, recent-event day files,
  the session log, dream-journal entries and current-state sections.
- **Lesson:** one kind of memory, a lasting topic file such as `feedback_prez-new-page-always-push.md`. Its file name
  starts with `feedback_`, `project_`, `reference_`, `user_` or `process_`.
- **Recent events:** the dated memories of what happened: the day files in `short-term/`, the session log and the
  dream journal. They are only added to and archived, never rewritten.
- **Central context:** everything an agent loads that is not memory: the rules files, identity, skills, context
  files and, later, ontologies (files that define a domain's terms and rules). Central context is definitions, and
  its record is git.
- **Record kind:** one kind of memory, with its own template, its own file form and its own table.
- **Template:** the definition of one record kind's file: its frontmatter fields, their order and formats, which
  fields are required, and its body sections.
- **`ws`:** the workspace command, the AI workspace's general command-line tool (`team-lib/executions/ws.py`).
- **Files mode:** memory is kept in files only, and the files are the record.
- **Database mode:** Postgres holds the record, and `ws` writes each file from it.
- **Cutover:** the switch of a machine from files mode to database mode, made with `ws mode postgres`.
- **Export:** writing a memory's file from its database row. **Import:** loading files into the database.
- **Reconcile:** the function that finds a memory file changed outside `ws`, records the change, and restores the
  file from the database.
- **Holding queue:** a local list of writes made while the database was unreachable, loaded when it returns.
- **Write log:** `runtime/state/memory-writes.jsonl` in the agent's folder, one line for every `ws` write.
- **Read history:** `runtime/state/memory-access.json`, the table of how often and how recently each lesson was read.
  It feeds the ranking of lessons in the memory index.
- **Embedding:** a list of numbers that stands for the meaning of a text, made by a language model, so that texts
  with similar meanings get similar numbers.
- **pgvector:** the Postgres extension that stores embeddings and finds the nearest ones to a query.
- **Valid time:** the dates during which a fact was true, kept separately from the date it was recorded.
- **History table:** the table that keeps every earlier version of every changed row.

## What the database adds

Files already hold memory well enough to read. The database adds the questions files cannot answer: what a memory
meant, what it said before, when a fact held, and how memories connect.

### Search by meaning

An agent finds a lesson whose words differ from the task's words. Today's search ranks lessons by shared words, and
each lesson's `aka:` list of everyday words widens the match. A task phrased in other words still misses the lesson.

- **Example:** a task says "the sticker sheet prints off-center". The lesson that answers it says the "OL5400 label
  stock drifts". The two share almost no distinctive word, but their meanings are close.
- **How:** a local model embeds each lesson's summary, `aka:` list and body, and pgvector finds the lessons nearest
  to the task. Those results merge with today's word ranking and with one step along each result's links (see
  "Search").

### A history of every change

An agent asks what a lesson said on a past date, or what changed in memory since then. Files show only their present
text, and git history answers only for someone who knows which file to look in.

- **Example:** "What did the client-invoicing lesson say on 1 November, and what has changed in it since?"
- **How:** a database trigger copies every changed row into the history table. For dates before the database was
  loaded, the answer comes from the file's git history.

### Dated facts

An agent asks what was true on a given date. A structured fact, such as a contract's mileage rate, is stored with
the dates it held. A new value closes the old one, so the database never holds two current answers.

- **Example:** "What mileage rate did the Acme contract carry in July?" returns the value valid in July and its
  source, even after a later contract changed it.
- **How:** the dated-facts table (see "Time"). Postgres refuses two versions of one fact whose dates overlap.

### Central context over time

An agent knows that a rule said one thing, changed on a given date, and why. Git holds every version of the rules,
but nothing links a change to the session and the lesson that caused it.

- **Example:** "What did the push rule say on 1 November, when did it change, and which session changed it?"
- **How:** a read-only copy of central context's git history, kept per section and linked to the session that made
  each change (see "Central context over time").

### Typed links

An agent follows how memories connect, several steps out. Today a lesson links to another only with an untyped
`[[name]]` in its body.

- **Example:** "Everything connected to the Acme contract's mileage" returns the lessons about it, the lessons they replaced,
  and the sessions they came from.
- **How:** one links table, where each link has a type: `about`, `same_as`, `supersedes`, `becomes`,
  `consolidated_from`, or untyped for today's `[[links]]`. A recursive query follows them.

### One record per person or company

An agent recognises that several names mean one person or company. "Sam", "Sam Rivera" and "SR" resolve to one
record, so a question about one name reaches memories filed under the others.

- **How:** `same_as` links and a list of names on the record. The dream wake (the nightly memory session) proposes
  links where names and meanings nearly match.

### Replaced lessons recorded once

An agent never receives a replaced lesson as current. Today a replacement is written three different ways.

- **How:** one encoding in the file (`status: superseded`, `superseded_by:`) that loads as a `supersedes` link. A
  lesson that became a tool's behaviour carries `promoted_to:`, which loads as a `becomes` link.

### Sessions as sources

An agent sees which session a memory came from and what else that session learned. This is the groundwork for
building memory straight from session transcripts.

- **How:** every write-log line names its session, and a lesson the dream wake builds from recent events carries
  `consolidated_from` links to the session blocks it drew on.

### Cluster summaries

An agent reads one summary for a group of related lessons instead of opening each one.

- **How:** the dream wake groups lessons that keep touching the same subject and writes a summary record for each
  group.

### Questions across all memory

An agent asks one question over the agent's own memories and every project's memories at once. Every row carries its
scope (the agent, or one project), so a question can span every scope or keep to one. Search keeps today's default
scope: the agent's lessons plus the project folders it is given.

### Write integrity

No write is lost, and every write can be traced. Every write is checked, runs inside a database transaction, leaves a
history row and a write-log line, and is held in a queue if the database is down. A nightly check matches the write
log against the history (see "Keeping files and database in step").

### Graphiti's capabilities, rebuilt in Postgres

Graphiti is an open-source memory system for AI agents. The workspace takes its capabilities and builds them in
Postgres beside the existing files, instead of adopting Graphiti itself.

| Graphiti does | Built here as | Section |
|---|---|---|
| Two time axes | History, dated facts | Time |
| Close a contradicted fact | Close on write | Time |
| One entity, many names | `same_as` links | Typed links |
| Hybrid search | Words, meaning, links | Search |
| Community summaries | Cluster summaries | Cluster summaries |
| Episodes | Sessions as sources | Sessions |
| Memory from conversations | Transcript proposals | Later work |

## The parts at a glance

Agents and skills write memory only through `ws`. `ws` writes Postgres first and then the memory file. Every reader
reads the files. Search also asks Postgres for what files cannot answer. Git keeps the files and the nightly backups.

<!-- diagram: Memory-database-parts -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  A[Agents, skills,<br/>debrief, dream wake] --> W[ws]
  W --> P[(Postgres)]
  W --> F[Memory files]
  F --> R[Readers: index,<br/>current-state,<br/>key lessons,<br/>dream wake, agents]
  F --> G[Git]
  P --> S[search_memory.py]
  F --> S
  P --> N[Nightly jobs:<br/>backup, table dump,<br/>restore drill,<br/>lost-write check]
  N --> G
```

- **Agents, skills, the debrief and the dream wake** decide what to remember. They call `ws` and never write a
  memory file directly.
- **`ws`** (`team-lib/executions/ws.py`) checks each write against the record kind's template, writes the row and
  the file under one lock, and logs the write.
- **Postgres** holds one table per record kind, plus the links, dated facts, history, read-history copy, embeddings
  and central-context history tables (see "What is stored, and where").
- **The memory files** stay in today's folders with today's names: the agent's in `agents/<name>/memory/`, a
  project's in its own `memory/`. Each is written from its row.
- **Readers** read the files: the memory index (`MEMORY.md`), current-state, each domain's key-lesson file, the dream
  wake, and agents opening a lesson with the Read tool.
- **`search_memory.py`** (`team-lib/skills/brief-subagent/search_memory.py`) is the one memory search. In database
  mode it reads rows from Postgres and adds search by meaning and links.
- **Nightly jobs** back up the database, dump the history, links and facts tables as sorted text, restore the backup
  once a week to prove it works, and check that no write was lost.
- **Git** keeps the memory files and the table dumps, so every change can be read as a diff.

## `ws`, the workspace command

`ws` is the AI workspace's general command-line tool, and its subcommands name what they act on: `ws memory update`
changes a memory, `ws mode` switches modes. Memory is its first job.

### Why `ws` exists

`ws` exists so that memory has one writer. When eleven programs edited lesson files in place, each with its own
idea of the file's format, fields were lost and files broke. One writer means every write is checked the same way,
logged the same way and behaves the same in both modes. The database then sits behind `ws` without any other program
noticing the change.

### What `ws` does

| Operation | Acts on | What it does |
|---|---|---|
| `memory add` | Lesson | Creates a lesson |
| `memory update` | Lesson | Sets or removes fields |
| `memory append` | Lesson | Adds body text |
| `memory body` | Lesson | Replaces the body |
| `memory supersede` | Lesson | Marks it replaced |
| `validate` | Any memory | Checks its template |
| `short-term add` | Day file | Adds a session block |
| `short-term archive` | Day file | Archives the day |
| `log add` | Session log | Adds a line |
| `log archive` | Session log | Moves old lines out |
| `journal add` | Dream journal | Adds an entry |
| `journal archive` | Dream journal | Archives entries |
| `state add-decision` | current-state | Adds a decision |
| `state add-note` | current-state | Adds a note |
| `state drop-note` | current-state | Removes a note |
| `state clear-notes` | current-state | Removes notes |
| `state set-blockers` | current-state | Replaces blockers |
| `state archive` | current-state | Moves old entries out |
| `fact set` | Dated fact | Closes old, adds new |
| `link add` | Typed link | Adds a link |
| `reconcile` | Memory files | Captures, restores |
| `import` | Database | Loads changed files |
| `export` | Memory files | Writes from rows |
| `status` | Database | Reports health |
| `mode` | Machine | Switches modes |
| `migrate` | Database | Applies schema changes |
| `setup` | Machine | Installs either mode |

The five `ws memory` operations and `ws validate` exist today in files mode. The rest arrive with the database work,
and every write operation runs in both modes. Programs can also call the `memory_edit` library function, which
combines several changes to one lesson in a single write.

### How `ws` writes

Every write follows the same steps, in both modes.

1. **Lock.** `ws` takes the memory folder's `.access-lock`, which the ranking and lesson promotion also take.
2. **Re-read.** It reads the current file inside the lock, so a write made a moment earlier is never undone.
3. **Change only what was named.** A field update changes the named fields and keeps every other field and the body
   byte for byte. Two writers changing different fields of one lesson never undo each other.
4. **Validate.** `memory_validate.py` checks the result against the kind's template and refuses a problem the write
   adds.
5. **Write.** In database mode, the row is written inside a transaction, then the file. In files mode, the file is
   the record. The file is replaced in one step, so no reader sees half a file.
6. **Log.** One line goes to the write log: the time, the session, the file, the operation, the fields and the mode.

`ws status` runs at the start of every `ws` command and in the nightly audit. A problem it finds becomes a finding
that the always-on assistant pane shows.

## What is stored, and where

Five record kinds are memory. Each has a file form and a table in the database, and each row is keyed by its scope (the agent, or one project) and its file name.

| Record kind | File | Stored as |
|---|---|---|
| Lesson | `<type>_<slug>.md` | Fields, body |
| Day file | `short-term/YYMMDD-*.md` | Exact text |
| Session log | `session-log.md` | Exact text |
| Journal entry | `dream-journal/*.md` | Exact text |
| State section | `state/<section>.md` | Exact text |

- **Lessons** are stored as fields plus a body. Each frontmatter field is a column, and the body is text. Rare fields
  share one extra-fields column. Because the file is built from its fields, exporting a lesson gives back its file
  exactly.
- **Day files, the session log and journal entries** are stored as their exact text. The session blocks of a day
  file, the lines of the log and the journal's entries are derived rows, so they can be queried one by one. Their
  archives (`short-term/_archive/`, `session-log-archive.md`, `dream-journal/_archive/`) are part of the same records.
- **current-state sections** (Blockers, Recent Decisions, Notes) each have a file in `memory/state/`, changed one
  entry at a time. Older entries move to `current-state-archive.md`, which is only appended to.
- **Two more kinds of data live inside lessons.** Typed links are a `links:` list in a lesson's frontmatter, and
  dated facts are a `facts:` list. Each also has its own table.

### Tables beside the records

| Table | Holds | Written by |
|---|---|---|
| Links | Typed links | `ws` |
| Dated facts | Facts, valid dates | `ws fact set` |
| History | Earlier row versions | A trigger |
| Read history | Copy of read counts | Nightly load |
| Embeddings | Meaning vectors | Embedding job |
| Central context | Rule versions | Nightly load |

The tables' exact columns are written by hand, because they use
Postgres features (pgvector, and a constraint that refuses overlapping dates) that the schema language cannot
generate. A test checks the tables against the schema.

### Generated files in memory folders

A memory folder also holds files built from memories, which are not memories themselves: the memory index
(`MEMORY.md` and `MEMORY-archive.md`), `current-state.md`, the domain key-lesson files in `indexes/`, `seeded.yaml`
and backups. Generators rebuild them from memories, so they have no rows and `ws` never writes them. Reconcile leaves
them alone.

### Central context stays in git

Rules, identity, skills and context files are definitions, reviewed in git with their own writers. Nothing that
writes memory can write them. The database keeps only a read-only copy of their history, for questions about time.

## Templates

Every memory file follows the template for its kind. A template fixes the frontmatter fields, their order, their
formats, which are required, and the body sections. `ws` writes every memory file from its template, so a file and
its row cannot disagree.

### The memory templates

- **Lessons** have one template per type: feedback, project, reference, user and process. They share their fields
  and differ in their required fields and body sections.
- **Day files** have a header and one block per session under a `## HH:MM — <session>` heading.
- **current-state sections** have one entry per line, in the order and caps the renderer applies.

### The lesson template

A lesson file is its frontmatter fields in the template's fixed order, then its body.

- **Fields:** `summary` (in the form "When you <situation>, <do this>, because <reason>"), `aka` (everyday words),
  `functions` and `domains` (the jobs and subjects it serves), `type`, `status`, `superseded_by`, `promoted_to`,
  `retired_target`, `importance`, `pin`, `created`, `last_updated`, `last_touched`, the workstream fields
  (`resolves_when`, `resume_via`, `close_signal`, `dormant_since`), the current-state fields (`cs_section`,
  `cs_headline`), `originSessionId`, `links` and `facts`. Rare fields follow the known fields in name order.
- **Formats:** one quoting style. A date-only value stays a date (`2026-12-01`), and a date with a time takes the
  form `2026-09-15T10:35:00Z`. `type` is the only field nested under `metadata:`, because Claude Code's own memory
  format reads it there.
- **Body sections:** the template names them, starting with a `**Why:**` line. `ws` refuses a write that removes or
  breaks a section. A lesson written before the template is never failed for a section it never had.
- **Comments:** YAML comments in frontmatter move into a named body section, since a file built from fields cannot
  carry them.

The template review settles the fields left over from older formats (`version`, `description`, `status_source`).

### How a template is enforced

The memory schema, written in LinkML (a schema language kept as one YAML file), defines the record kinds, their
fields, their templates and their file forms. A build step turns it into a committed rules file that
`memory_validate.py` reads, so `ws`, the write guard and the nightly checks enforce one definition.

- **`ws` renders** every file from its fields in template order.
- **`memory_validate.py` checks** every write against the template its kind names, so a file of one kind is never
  held to another kind's rules.
- **A nightly pass restores order.** A lesson an agent edited directly is put back into template form through `ws`,
  keeping every value.

Every other kind of file the workspace writes (briefs, handoffs, context files and more) also gets a template, as its
own piece of work. It uses the same renderer and validator.

## Writing a memory

A write in database mode lands in Postgres first, inside a transaction, and the file is written right after under the
same lock. If the database is down, the file is still written and the write waits in the holding queue.

<!-- diagram: One-write-in-database-mode -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  C[Agent calls ws] --> L[Take lock,<br/>re-read file]
  L --> V{Valid?}
  V -->|no| X[Refuse,<br/>name the problem]
  V -->|yes| D{Database<br/>up?}
  D -->|yes| T[Transaction:<br/>row + history row]
  T --> F[Write file]
  D -->|no| Q[Write file,<br/>hold in queue]
  F --> G[Write-log line]
  Q --> G
```

- **Field updates** name the fields they change. The rest of the row and the file stay as they were.
- **current-state entries change one at a time.** Each `ws state` operation re-reads the section inside the lock,
  skips a duplicate, and applies the section's caps, pruning and pins in the same write. Two debriefs that finish
  together both keep their notes.
- **Recent events are only added or archived.** `ws short-term add` creates the day file from its template when it
  is missing and adds the session's block. `ws log add` and `ws journal add` work the same way.
- **The same command works in files mode.** There the file is the record, and no database is touched.

After the cutover, only `ws` writes memory files. The write guard, a check that runs before Claude Code's Edit and
Write tools act, refuses an agent's direct write to any memory file and names the `ws` command to use instead.

## Reading memory

Every reader keeps reading the files, in both modes. `ws` writes each file right after its row, so the files are
always current.

- **The memory index** (`MEMORY.md`) loads at the start of the agent's sessions, at the same path and in the same
  format. It ranks lessons by use and recency.
- **current-state.md** is built entirely by its renderer from the section files and the lessons' workstream fields.
  The renderer only reads.
- **Each domain's key-lesson file** is rebuilt nightly from the lessons, as today.
- **The dream wake and agents** open memory files with the Read tool, as today.

### Read history

Read history stays in `memory-access.json`, in both modes. Each night a fold reads every lesson read, edit and write
from the session transcripts and updates each lesson's read count and strength. The ranking's two-strength score
(how often a lesson is read, and how stable that habit is) comes from this table. The database loads a copy for its
own queries and computes the same scores from it. Reads after the last fold can answer "what was read today", but
never change a score.

## Search

`search_memory.py` keeps its command line, its flags, its output and its one ranker. In database mode it adds search
by meaning and along links, and merges the three rankings.

<!-- diagram: How-search-ranks-lessons -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  Q[Task text] --> C["corpus(): lesson rows"]
  C --> W["Word ranking: rank()"]
  C --> M[Meaning:<br/>pgvector]
  W --> K[One step<br/>along links]
  M --> K
  W --> R[Merge by<br/>rank position]
  M --> R
  K --> R
  R --> O[Paths and<br/>summaries]
```

### What carries over

Everything `search_memory.py` does today works the same in database mode.

- **Words:** common words are dropped, each word is reduced to its stem, and each is weighted by how rare it is
  across memory and in each field.
- **Fields:** a match in the file name, summary or `aka:` list counts most, then tags, then the body.
- **Scope:** `--memory-dir` adds a project's lessons to the agent's and never replaces them. A project's own folder
  name counts no more than the weakest other word in the query.
- **Output:** each result's file path and full summary, so agents open lessons exactly as today.
- **Replaced lessons** are left out.

### What the database adds

- **One switch in `corpus()`.** The function that loads the lesson rows reads them from Postgres instead of the
  files, in the same shape. `rank()` stays the one word ranker, so the brief builder and the recall eval, which call
  both functions, change mode with the command.
- **Meaning.** Each lesson's summary, `aka:` list and body are embedded by a local model, with long bodies split into
  pieces. The task text is embedded the same way, and pgvector finds the nearest lessons.
- **Links.** The best results pull in the lessons they link to, one step out, at a lower rank.
- **Merging.** The three lists merge by reciprocal rank: each lesson scores by its position in each list. The merge
  weights are fitted on half of the recorded search queries and judged on the other half.
- **A tool form.** An MCP wrapper (a tool server Claude Code can call) offers the same search and returns the same
  list as the command.
- **Fallback.** Without the model or the database, search falls back to the word ranking, then to the files-mode
  code, and says which it used.

Folders outside the database, such as a worktree's memory or a team repo's memory, are read from disk at query time,
as today. Central-context versions never join the lesson rows, so they do not change any lesson's ranking.

### Shadow first, then live

Database search runs in shadow until the cutover. Live searches use the files, and the database search runs beside
them on recorded queries. It must first give the identical word ranking, then find every lesson today's search finds
and more of the ones it misses, within the speed limit. `ws mode postgres` then turns on database writes and database
search together, so search never reads a database that lags the files.

### What search does not fix

Search helps only when it runs. Whether an agent searches at all is the job of the recall rule and the recall skill,
described in the context-loading design.

## Time

Memory answers three separate questions about time, and each has its own part.

| Question | Answered by | Applies to |
|---|---|---|
| When did it happen? | Date, session | Recent events |
| How reachable is it now? | Two-strength score | Lessons |
| Is it still true? | Valid time, history | Facts, rules |

The three stay apart. The ranking never uses validity, and search never hides a lesson for being rarely read. Only a
lesson marked replaced drops out of default results.

### The history table

A trigger copies every changed row into the history table, with the time of the change. "What did this lesson say on
a date" and "what changed since" are queries over it. For recent events, history is kept on the derived rows (the
session blocks, log lines and journal entries), which are only ever added. Copying the whole session log at every
change would add about a megabyte a day of near-identical text.

### Dated facts and the no-overlap rule

A dated fact has a subject, a predicate, a value, the date it became true, the date it stopped, and a source. Postgres
refuses two versions of one fact whose dates overlap. An unknown start date is stored as open, with a flag saying it
is unknown, and no date is ever invented for an existing memory.

- **Contradiction closing.** When `ws fact set` writes a value that differs from the current one, it closes the old
  version's dates and links the two.
- **Conflicting lessons.** Lessons are prose and carry no structured facts to compare. The dream wake finds lessons
  that contradict each other and proposes a `superseded_by:` for a person to approve.

### Central context over time

The database keeps a read-only copy of the history of central context, so an agent can know what a rule said on a
date, when it changed, and why.

- **Git stays the record.** Every change is already a commit with a date, an author and a message. The database loads
  new commits nightly for the rules source, identity, skills, context files and, later, ontologies.
- **Versions are kept per section.** A rules file holds many rules, so each version is split by heading, and "rule X"
  is the section that states it.
- **Each change links to its cause.** Session transcripts record every `git commit` a session ran, which links a
  version to the session that made it and to that session's memories. A `Claude-Session` line in the commit message
  confirms the link where it is present. A lesson's `promoted_to:` links it to the version where it became a rule.
- **It has its own query.** Central context is asked about with its own command, beside the memory history, so its
  text never joins lesson search.

## Keeping files and database in step

The files and the database must always match, because the files are what every reader reads.

- **The reconcile function** (`ws reconcile`) compares each memory file with the fingerprint of its last export. A
  file that differs was changed outside `ws`. Its change is first loaded as a proposed change, with a finding naming
  the file and the difference, and only then is the file restored from the database. `ws` runs it before rewriting a
  file, and the nightly check runs it over every memory file.
- **The holding queue.** While the database is down, `ws` writes the file at once and holds the write in a local
  queue with the file's new fingerprint. When the database returns, one loader drains the queue in order, and
  reconcile recognises those files as `ws`'s own.
- **The lost-write check.** Every night, each database-mode write-log line must have its history row, each
  files-mode line its import line, and each history row its log line.
- **The nightly template pass and import.** Before the cutover, the files are the record. Each night the template pass
  puts directly edited lessons back into template form, and then `ws import` loads only the changed files into the
  database, one write-log line per changed row.

## Modes and switching

Files mode and database mode are both permanent choices, and `ws` is the one interface in both. Skills, the debrief
and the dream wake call `ws` and never need to know the mode.

| Capability | Files mode | Database mode |
|---|---|---|
| Record | Files in git | Postgres |
| Writes | `ws` | `ws` |
| Memory files | The record | Written from rows |
| Readers | Files | Files |
| Install | Nothing extra | Postgres, pgvector |
| Search | Words | Words, meaning, links |
| Time questions | Git history | History, dated facts |

- **`ws mode files`** drains the holding queue, runs reconcile, and stops writing the database. The files already
  hold everything, including links and dated facts.
- **`ws mode postgres`** loads the files into the existing database as a diff, keeping its history, and checks that a
  round trip from files to database and back changes nothing.
- **A rollback keeps the history.** Writes made in files mode during a rollback load as import lines when the
  database mode returns, so they appear in the history.

## Protecting the database

The database runs on one machine and holds the agent's whole memory, so it is protected against the failures that
machine can have.

- **It starts by itself.** Postgres runs as a system service that starts at boot.
- **It is private.** Postgres listens on its local socket only, and the health check fails if any network port
  answers. Connections use the operating system's user, so no password is stored.
- **Routine upgrades cannot stop it.** The Postgres and pgvector packages are held back from routine system updates,
  because a new major version cannot start on the old data folder. A major upgrade follows a runbook, rehearsed first
  on a restored copy.
- **Backups.** A full backup runs nightly to a folder git ignores, kept for 30 days. The history, links and facts
  tables are also dumped nightly as sorted text to a private git repo, so a diff shows which rows changed.
- **The restore drill.** Once a week, the dream cycle restores the last backup into a scratch database and compares
  it with the live one. A failed drill is a critical finding.
- **Schema changes are read and rehearsed.** Each change is a numbered migration that a person reads, applied first
  to a restored copy, then by `ws migrate`.

## On a teammate's machine

A teammate's machine runs files mode by default, and nothing changes for them until they choose database mode.

- **Team repos keep their memory as files in git.** The database on a machine that has one reads them from disk and
  never writes them.
- **`ws` behaves the same.** A teammate's skills call the same `ws` commands, which write files.
- **`ws setup`** installs either mode, with guides for Windows, macOS and Linux.

## Files that implement it

The existing files it builds on, in team-lib:

| File | Job |
|---|---|
| `executions/ws.py` | The workspace command |
| `executions/memory_validate.py` | One set of checks |
| `executions/allow_memory_writes.py` | The write guard |
| `executions/memory_access.py` | Read-history fold |
| `executions/rerank_memory_index.py` | Builds the index |
| `executions/regen_current_state.py` | Builds current-state |
| `skills/brief-subagent/search_memory.py` | Memory search |
| `executions/recall_eval.py` | Measures recall |

The new parts it adds:

- **The memory schema** in LinkML, and the rules file generated from it, which `memory_validate.py` reads.
- **The memory templates**, one per record kind, and one renderer that writes a file from any template.
- **The database layer behind `ws`:** the tables, the import, the export, reconcile, the holding queue and its
  loader, and the numbered migrations.
- **The nightly jobs:** the lost-write check, the backup, the table dump and the restore drill.
- **Database search** behind `corpus()`, the embedding job, and the MCP wrapper.
- **The central-context history loader** and its query command.
