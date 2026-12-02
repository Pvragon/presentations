---
template: plan
version: 0.3.1
summary: "How the AI workspace's memory works once Postgres holds it: what the new memory system adds (search by meaning, a history of every change, dated facts, central context over time, typed links), what the ws workspace command is and does, what is stored where, the memory templates, and how writing, reading, search, time, file sync, modes and protection work. The design companion to the knowledge-layer plan."
created: 2026-12-02
last_updated: 2026-12-02
maintainer: rowan-anicca
status: draft
---

# How memory works in the database

An agent in the ai-workspace learns from its work and keeps what it learns as memory: lessons, recent events, a
session log, a dream journal and the sections of a current-state page. In this design those memories also live in a
Postgres database, which answers questions about meaning, time and connections that files cannot, while the files
stay what every reader reads. The order in which the parts are built, and the checks each step must pass, are in the
[knowledge-layer plan](https://prez.prgn.ai/drafts/261128-knowledge-layer-plan). How an agent gets its starting
context is in the [context-loading design](https://prez.prgn.ai/pvragon/261128-context-loading-design).

Today memory runs in files mode, and `ws` has its five lesson operations and `validate`. The database, the other
`ws` operations, the templates and the new search are designed and not yet built.

## Design summary

- **A machine runs memory in one of three states.** In files mode, the files are the record and no database exists.
  With a database beside the files, the files are still the record and a nightly import keeps a database copy for
  trials. In database mode, Postgres is the record and every memory is a row.
- **`ws` is the one program that writes memory, in every state.** `ws`, the workspace command, checks every write,
  logs it, and in database mode writes the row and the file together. Until the cutover, agents may also edit lessons
  directly, under a check. After it, only `ws` writes memory files.
- **The files stay what every reader reads.** In database mode each file is written from its row, so it is always
  current.
- **The new system adds what files alone cannot give:** search by meaning, a history of every change, facts with the
  dates they held, links followed several steps out, and a history of the workspace's own rules.
- **Files mode stays a permanent choice.** It is the default for a new install and for teammates. Switching either
  way is one command, and it loses nothing.

## Glossary

- **Memory:** a record kept in a memory folder. There are five kinds of memory: lessons, recent-event day files,
  the session log, dream-journal entries and current-state sections.
- **Lesson:** one kind of memory, a lasting topic file such as `feedback_prez-new-page-always-push.md`. Its file name
  starts with a type prefix such as `feedback_`, `project_`, `reference_`, `user_` or `process_`.
- **Recent events:** the dated memories of what happened: the day files in `short-term/`, the session log and the
  dream journal. They are only added to and archived, never rewritten.
- **Session log:** `session-log.md`, one line per finished session.
- **Dream journal:** `dream-journal/`, one entry per dream wake, holding what that wake noticed.
- **current-state:** `current-state.md`, the page listing what is in flight, handed off, blocked and decided. It is
  generated from the lessons' workstream fields and from its section files.
- **Workstream fields:** the lesson fields that track a piece of ongoing work, such as `status`, `resolves_when` and
  `resume_via`.
- **Debrief:** the end-of-session routine that writes the session's lessons and recent events.
- **Dream wake:** the nightly unattended session that consolidates memory: it turns recent events into lessons,
  checks memory and writes the dream journal.
- **Central context:** everything an agent loads that is not memory: the rules files, identity, skills, context
  files and, later, ontologies (files that define a domain's terms and rules). Central context is definitions, and
  its record is git.
- **Record kind:** one kind of memory, with its own file form and its own table.
- **Template:** the definition of one kind of file: its frontmatter fields, their order and formats, which fields
  are required, and its body sections.
- **LinkML:** a schema language kept as one YAML file. The memory schema is written in it.
- **`ws`:** the workspace command, the AI workspace's general command-line tool (`team-lib/executions/ws.py`).
- **Files mode, database mode:** whether the files or Postgres hold the record on a machine.
- **Cutover:** the switch of a machine from files mode to database mode, made with `ws mode postgres`.
- **Export:** writing a memory's file from its database row. **Import:** loading files into the database.
- **Write guard:** a check that runs before Claude Code's Edit and Write tools change a memory file, and can refuse
  the change.
- **Reconcile:** the function that finds a memory file changed outside `ws`, records the change, and restores the
  file from the database.
- **Holding queue:** a local list of writes made while the database was unreachable, loaded when it returns.
- **Write log:** `runtime/state/memory-writes.jsonl` in the agent's folder, one line for every `ws` write.
- **Read history:** `runtime/state/memory-access.json`, the table of how often and how recently each lesson was read.
  A nightly fold, a job that reads the session transcripts, updates it.
- **Embedding:** a list of numbers that stands for the meaning of a text, made by a language model, so that texts
  with similar meanings get similar numbers.
- **pgvector:** the Postgres extension that stores embeddings and finds the nearest ones to a query.
- **Valid time:** the dates during which a fact was true, kept separately from the date it was recorded.
- **History table:** the table that keeps every earlier version of every changed row.
- **Finding:** an item on the nightly findings list, which a nightly repair session fixes when the fix is mechanical and
  otherwise leaves for a person.

## What the new memory system adds

The new system answers what a memory means, what it said before, when a fact held, and how memories connect. Some of
these need the database. Others come from the redesign of the files and `ws`, and work in files mode too.

### Search by meaning

An agent finds a lesson whose words differ from the task's words. Today's search ranks lessons by shared words, and
each lesson's `aka:` list of everyday words widens the match. A task phrased in other words still misses the lesson.

- **Example:** a task says "the sticker sheet prints off-center". The lesson that answers it says the "OL5400 label
  stock drifts". The two share almost no distinctive word, but their meanings are close.
- **How:** a local model embeds each lesson's summary, `aka:` list and body, and pgvector finds the lessons nearest
  to the task. Those results merge with today's word ranking and with the lessons the best results link to (see
  "Search"). This needs the database.

### A history of every change

An agent asks what a lesson said on a past date, or what changed in memory since then. Files show only their present
text, and git history answers only for someone who knows which file to look in.

- **Example:** "What did the client-invoicing lesson say on 1 November, and what has changed in it since?"
- **How:** a database trigger copies every changed row into the history table. For dates before the database was
  loaded, the answer comes from the file's git history. This needs the database.

### Dated facts

An agent asks what was true on a given date. A structured fact, such as a contract's mileage rate, is stored with
the dates it held. A new value closes the old one, so memory never holds two current answers.

- **Example:** "What mileage rate did the Acme contract carry in July?" returns the value valid in July and its
  source, even after a later contract changed it.
- **How:** a `facts:` list in the lesson's file keeps every version with its dates, in both modes. The database adds
  a table that refuses two versions of one fact whose dates overlap, and answers date questions across all memory at
  once (see "Time").

### Central context over time

An agent knows that a rule said one thing, changed on a given date, and why. Git holds every version of the rules,
but nothing links a change to the session and the lesson that caused it.

- **Example:** "What did the push rule say on 1 November, when did it change, and which session changed it?"
- **How:** a read-only copy of central context's git history in the database, kept per section and linked to the
  session that made each change (see "Central context over time"). This needs the database.

### Typed links

An agent follows how memories connect, several steps out. Today a lesson links to another only with an untyped
`[[name]]` in its body.

- **Example:** "What replaced this lesson, and which sessions was its replacement built from?" follows a
  `supersedes` link and then `consolidated_from` links.
- **Link types:** `supersedes` (a lesson replaced by another), `becomes` (a lesson that became a tool's behaviour or
  a rule), `consolidated_from` (a lesson built from recent events), `same_as` (two memories about the same person or
  company), and untyped for today's `[[links]]`. `about` and `evidenced_by` link memories to ontology terms when
  ontologies arrive.
- **Targets:** a link points at a memory by its file name, at a session block of a day file by date and session, and
  later at an ontology term.
- **Where each is written:** `same_as` and `consolidated_from` go in the lesson's `links:` list. `supersedes` and
  `becomes` come from the `superseded_by:` and `promoted_to:` fields. Untyped links come from the body's `[[links]]`.
  All of them are in the files, in both modes.
- **How:** the database holds every link in one table and follows them several steps in one query.

### One identity per person or company

An agent recognises that several names mean one person or company. "Sam", "Sam Rivera" and "SR" resolve to one
identity, so a question about one name reaches memories filed under the others.

- **How:** `same_as` links between the memories about one person or company, and a list of their names. The dream
  wake proposes links where names and meanings nearly match. The links work in both modes, and the database follows
  them in one query. Where the list of names lives is settled when this part is built.

### Replaced lessons recorded once

An agent never receives a replaced lesson as current. Today a replacement is written three different ways.

- **How:** one encoding in the file (`status: superseded`, `superseded_by:`), in both modes. In the database it loads
  as a `supersedes` link. A lesson that became a tool's behaviour carries `promoted_to:`, which loads as a `becomes`
  link.

### Sessions as sources

An agent sees which session a memory came from and what else that session learned.

- **How:** each write-log line names its session when it runs inside one. Jobs started by cron have none, so a lesson
  the dream wake builds carries `consolidated_from` links to the session blocks it drew on. The database joins these
  into one query.

### Cluster summaries

An agent reads one summary for a group of related lessons instead of opening each one.

- **How:** the dream wake groups lessons that keep touching the same subject and writes a summary for each group,
  linked to its members. The summary's record form is settled when this part is built.

### Questions across all memory

An agent asks one question over the agent's own memories and every project's memories at once. Every row carries its
scope (the agent, or one project), so a database query can span every scope or keep to one. This needs the
database. Search keeps today's
default scope: the agent's lessons plus the project folders it is given.

### Write integrity

No write is lost, and every write can be traced. In every mode, `ws` checks each write and logs it, except on a
teammate's machine, which has no agent folder for the log. In database mode
each write also runs inside a transaction, leaves a history row, and waits in a queue if the database is down. A
nightly lost-write check matches the write log against the history (see "Keeping files and database in step").

### Graphiti's capabilities, rebuilt in Postgres

Graphiti is an open-source memory system for AI agents. Its capabilities are built here in Postgres beside the
existing files.

| Graphiti does | Built here as | Section |
|---|---|---|
| Two time axes | History, dated facts | Time |
| Close a contradicted fact | Close on write | Time |
| One entity, many names | `same_as` links | One identity |
| Hybrid search | Words, meaning, links | Search |
| Community summaries | Cluster summaries | Cluster summaries |
| Episodes | Sessions as sources | Sessions as sources |
| Memory from conversations | Transcript proposals | Not in this design |

Building memory straight from session transcripts is planned as the next piece of work after this design.

## The parts at a glance

Agents and skills write memory only through `ws`. In database mode `ws` writes Postgres first and then the memory
file. Every reader reads the files. Search also asks Postgres for what files cannot answer.

<!-- diagram: Memory-database-parts -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  A[Agents, skills,<br/>debrief, dream wake] --> W[ws]
  W --> P[(Postgres)]
  W --> F[Memory files]
  W --> L[Write log]
  F --> R[Readers: index,<br/>current-state,<br/>key lessons,<br/>dream wake, agents]
  F --> S[search_memory.py]
  P --> S
  F --> G[Git]
  P --> N[Nightly<br/>table dump]
  N --> G
  P --> K[Nightly backup]
  K --> B[(Local folder,<br/>not in git)]
```

- **Agents, skills, the debrief and the dream wake** decide what to remember. They call `ws`. After the cutover the
  write guard refuses their direct edits to memory files.
- **`ws`** (`team-lib/executions/ws.py`) checks each write against its kind's rules, writes the row and the file
  under one lock, and adds a line to the write log.
- **Postgres** holds one table per record kind, plus the links, dated facts, history, read-history copy, embeddings
  and central-context history tables (see "What is stored, and where").
- **The memory files** stay in today's folders with today's names: the agent's in `agents/<name>/memory/`, a
  project's in its own `memory/`.
- **Readers** read the files: the memory index (`MEMORY.md`), current-state, each domain's key-lesson file (the top
  lessons for one subject, imported by projects that declare it), the dream wake, and agents opening a lesson with the
  Read tool.
- **`search_memory.py`** (`team-lib/skills/brief-subagent/search_memory.py`) is the one memory search. In database
  mode it reads rows from Postgres and adds search by meaning and links.
- **Nightly jobs** back up the database to a local folder, dump the history, links and facts tables as sorted text to
  a private git repo, and check that no write was lost. Once a week a restore drill proves the backup works.
- **Git** keeps the memory files and the table dumps, so every change can be read as a diff. The debrief commits the
  memory its session wrote, and the nightly jobs commit their own outputs.

## `ws`, the workspace command

`ws` is the AI workspace's general command-line tool, and its subcommands name what they act on: `ws memory update`
changes a lesson, `ws mode` switches modes. Memory is its first job.

### Why `ws` exists

`ws` exists so that memory has one writer. When eleven programs edited lesson files in place, each with its own
idea of the file's format, fields were lost and files broke. One writer means every write is checked the same way,
logged the same way and behaves the same in every mode. The database then sits behind `ws` without any other program
noticing the change.

### What `ws` does

| Operation | Acts on | What it does |
|---|---|---|
| `memory add` | Lesson | Creates a lesson |
| `memory update` | Lesson | Sets or removes fields |
| `memory append` | Lesson | Adds body text |
| `memory body` | Lesson | Replaces the body |
| `memory supersede` | Lesson | Marks it replaced |
| `validate` | Memory file | Checks its rules |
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

Today `ws` has the five `ws memory` operations and `ws validate`, which checks lessons only. The other operations come
with this design, and every write operation runs in both modes. Programs can also call the `memory_edit` library
function, which combines several changes to one lesson in a single write.

### How `ws` writes

Every write follows the same steps.

1. **Lock.** `ws` takes the memory folder's `.access-lock`, which the ranking and lesson promotion also take.
2. **Re-read.** It reads the current file inside the lock, so a write made a moment earlier is never undone.
3. **Reconcile.** In database mode, it first checks that the file still matches its last export. A file changed
   outside `ws` is captured before it is touched (see "Keeping files and database in step").
4. **Change only what was named.** A field update changes the named fields and keeps every other field and the body
   byte for byte. Two writers changing different fields of one lesson never undo each other.
5. **Validate.** `memory_validate.py` checks the result against its kind's rules and refuses a problem the write
   adds.
6. **Write.** In database mode, the row is written inside a transaction, then the file. In files mode, the file is
   the record. The file is replaced in one step, so no reader sees half a file.
7. **Log.** One line goes to the write log: the time, the session, the file, the operation and the fields. Each line
   also names the mode it was written in. On a teammate's machine, which has no agent folder, the log is skipped.

`ws status` runs at the start of every `ws` command and in the nightly audit of the workspace. A problem it finds becomes a finding
that the always-on assistant pane, a terminal kept open on the user's desktop, shows.

## What is stored, and where

Five record kinds are memory. Each has a file form and a table in the database.

| Record kind | File | Stored as |
|---|---|---|
| Lesson | `<type>_<slug>.md` | Fields, body |
| Day file | `short-term/YYMMDD-*.md` | Exact text |
| Session log | `session-log.md` | Exact text |
| Journal entry | `dream-journal/*.md` | Exact text |
| State section | `state/<section>.md` | Exact text |

- **Keys.** Every record row is keyed by its scope (the agent, or one project) and its file name.
- **Lessons** are stored as fields plus a body. Each frontmatter field is a column, the body is text, and rare
  fields share one extra-fields column. Because the file is built from its fields, exporting a lesson gives back its
  file exactly.
- **Day files, the session log, journal entries and state sections** are stored as their exact text. Their parts are
  derived rows, so they can be queried one by one: a day file's session blocks and the log's lines are keyed by date,
  kind and session.
- **Archives belong to their record kind:** `short-term/_archive/`, `session-log-archive.md`,
  `dream-journal/_archive/` and `current-state-archive.md` are only appended to, through `ws` archive operations.
- **current-state sections** (Blockers, Recent Decisions, Notes) each get a file in `memory/state/`, created with
  this design and changed one entry at a time.
- **Links and dated facts** live inside lessons in the files, as a `links:` list and a `facts:` list. Each also has
  its own table.
- **Reconcile covers all five kinds,** and nothing else.

### Tables beside the records

| Table | Holds | Written by |
|---|---|---|
| Links | Typed links | `ws` |
| Dated facts | Facts, valid dates | `ws fact set` |
| History | Earlier row versions | A trigger |
| Read history | Copy of read counts | Nightly load |
| Embeddings | Meaning vectors | Embedding job |
| Central context | Rule versions | Nightly load |

The tables are written by hand, because they use Postgres features (pgvector, and a constraint that refuses
overlapping dates) that LinkML cannot generate. A test checks them against the memory schema.

### Generated files in memory folders

A memory folder also holds files built from memories, which are not memories themselves: the memory index
(`MEMORY.md` and `MEMORY-archive.md`), `current-state.md`, the domain key-lesson files in `indexes/`, `seeded.yaml`
(written by the tool that sets up long automated jobs) and backups. Generators rebuild them, so they have no rows, `ws` never writes
them and reconcile leaves them alone.

### Central context stays in git

Rules, identity, skills and context files are definitions, reviewed in git with their own writers. Nothing that
writes memory can write them. The database keeps only a read-only copy of their history, for questions about time.

## Templates

Lessons, day files and current-state sections each follow a template. A template fixes the frontmatter fields, their
order, their formats, which are required, and the body sections. The session log and the dream journal keep today's
forms.

### The memory templates

- **Lessons** have one template per type: feedback, project, reference, user and process. They share their fields
  and differ in their required fields and body sections. `ws` writes every lesson file from its fields in template
  order, so a file and its row cannot disagree.
- **Day files** have a header and one block per session under a `## HH:MM — <session>` heading. `ws short-term add`
  creates a missing day file from its template.
- **current-state sections** hold one entry per line, in the order, caps and pins the renderer applies.
- **Exact-text kinds are stored as written.** `ws` checks a day file, section file, log line or journal entry against
  its form and stores the text it was given.

### The lesson template

A lesson file is its frontmatter fields in the template's fixed order, then its body.

- **Fields:** lessons carry `name`, `summary` (in the form "When you <situation>, <do this>, because <reason>"),
  `aka` (everyday words), `functions` and `domains` (the jobs and subjects it serves), `type`, `status`,
  `superseded_by`, `promoted_to`, `retired_target`, `importance`, `pin`, `created`, `last_updated`, `last_touched`,
  `maintainer`, `tags`, the workstream fields (`resolves_when`, `resume_via`, `close_signal`, `dormant_since`), the
  current-state fields (`cs_section`, `cs_headline`), `originSessionId`, `links` and `facts`. The template fixes their
  order. Fields it does not name follow the known fields in name order. The template review settles the fields left
  over from older formats (`version`, `description`, `status_source`).
- **Formats:** one quoting style. A date-only value stays a date (`2026-12-01`), and a date with a time takes the
  form `2026-09-15T10:35:00Z`. `type` is the only field allowed under `metadata:`, because Claude Code's own memory
  format reads it there. Today most lessons carry `type` at the top level, some also under `metadata:`, and the
  template review sets the one form.
- **Body sections:** the template names them, starting with a `**Why:**` line. `ws` refuses a write that removes or
  breaks a section. A lesson written before the template is never failed for a section it never had.
- **Comments:** YAML comments in frontmatter move into a named body section, since a file built from fields cannot
  carry them.

### How a template is enforced

The memory schema, written in LinkML, defines the record kinds, their fields, their templates and their file forms. A
build step turns it into a committed rules file that `memory_validate.py` reads, so `ws`, the write guard and the
nightly linter (`memory_self_check.py`) enforce one definition.

- **`ws` renders** every lesson from its fields in template order.
- **`memory_validate.py` checks** every write against the template its kind names, so a file of one kind is never
  held to another kind's rules.
- **A nightly pass restores order.** Before the cutover, agents may still edit lessons directly. Each night a pass
  puts any such lesson back into template form through `ws`, keeping every value.

Every other kind of file the workspace writes (briefs, handoffs, context files and more) also gets a template, using
the same renderer and validator.

## Writing a memory

A write in database mode lands in Postgres first, inside a transaction, and the file is written right after under the
same lock. If the database is down, the file is still written and the write waits in the holding queue.

<!-- diagram: One-write-in-database-mode -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  C[Agent calls ws] --> L[Take lock,<br/>re-read file,<br/>reconcile]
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
- **Recent events are only added or archived.** `ws short-term add`, `ws log add` and `ws journal add` add a block, a
  line or an entry.
- **The same command works in files mode.** There the file is the record, and no database is touched.

### Who may write a memory file

- **Before the cutover,** agents may still edit lessons directly with the Edit and Write tools. The write guard checks
  each such edit and refuses only a problem it adds, such as a broken field.
- **After the cutover,** only `ws` writes memory files. The write guard refuses an agent's direct edit to any memory
  file and names the `ws` command to use instead.
- **Edits the guard cannot see,** such as a shell command, a person's edit in an editor or a `git revert`, are caught
  by reconcile (see "Keeping files and database in step").

## Reading memory

Every reader keeps reading the files, in every mode. In database mode `ws` writes each file right after its row, so
the files are always current.

- **The memory index** (`MEMORY.md`) loads at the start of the agent's sessions, at the same path and in the same
  format. It ranks lessons by use and recency.
- **current-state.md** is built entirely by its renderer from the section files and the lessons' workstream fields.
  The renderer only reads.
- **Each domain's key-lesson file** is rebuilt nightly from the lessons.
- **The dream wake and agents** open memory files with the Read tool.

### Read history

Read history stays in `memory-access.json`, in every mode. Each night the fold reads the session transcripts and
counts every Read, Edit and Write of a lesson in the agent's own memory folder. It updates each lesson's read count
and strength, which measures how settled the habit of reading it is. The ranking's score comes from those two values, the time since the last read and a lesson's importance floor.
Project lessons get no read history. The database loads a copy of the table for its own queries and computes the same
scores from it. Reads since the last fold come straight from the transcripts when asked about, such as "what was read
today", and never change a score.

## Search

`search_memory.py` keeps its command line, its flags, its output and its one word ranker. In database mode it adds
search by meaning and along links, and merges the three result lists.

<!-- diagram: How-search-ranks-lessons -->
```mermaid
flowchart TD
  %%{init: {"flowchart": {"nodeSpacing": 22, "rankSpacing": 32}}}%%
  C["corpus(): all lesson rows"] --> W["Word ranking: rank()"]
  Q[Task text] --> W
  C --> M[Meaning:<br/>pgvector]
  Q --> M
  W --> K[Lessons the best<br/>results link to]
  M --> K
  W --> R[Merge the<br/>three lists]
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

- **One switch in `corpus()`.** The function that loads every lesson row reads them from Postgres instead of the
  files, in the same shape. `rank()` stays the one word ranker. The brief builder (which writes subagents' briefs)
  and the recall eval (which measures whether agents find and use the right lesson) call both functions, so they
  change mode with the command.
- **Meaning.** Each lesson's summary, `aka:` list and body are embedded by a local model, with long bodies split into
  pieces. The task text is embedded the same way, and pgvector finds the nearest lessons.
- **Links.** A third list holds the lessons that the best results link to, one step out.
- **Merging.** The three lists merge by reciprocal rank: each lesson scores by its position in each list. The merge
  weights and the score below which results are dropped are fitted on half of the recorded search queries. They are
  judged on the other half and on four runs of the recall eval.
- **A tool form.** An MCP wrapper (a tool server Claude Code can call) offers the same search and returns the same
  list as the command.
- **Fallback.** Without the model or the database, search falls back to the word ranking, then to the files-mode
  code, and says which it used.

Folders outside the database, such as a worktree's memory or a team repo's memory, are read from disk at query time.
Central-context versions never join the lesson rows, so they do not change any lesson's ranking.

### Shadow first, then live

Database search runs in shadow until the cutover. Live searches use the files, and the database search runs beside
them on recorded queries. It must first give the identical word ranking. It must then find every lesson today's
search finds and more of the ones it misses, within a speed limit measured from today's search. `ws mode postgres`
turns on database writes and database search together, so search never reads a database that lags the files.

### What search does not fix

Search helps only when it runs. Whether an agent searches at all depends on the workspace rule that sends every
agent to search memory before it acts, described in the context-loading design.

## Time

Memory answers three separate questions about time, and each has its own part.

| Question | Answered by | Applies to |
|---|---|---|
| When did it happen? | Date, session | Recent events |
| How reachable is it now? | Read-history score | Lessons |
| Is it still true? | Valid time, history | Facts, rules |

The three stay apart. The ranking never uses validity, and search never hides a lesson for being rarely read. Only a
lesson marked replaced drops out of default results.

### The history table

A trigger copies every changed row into the history table, with the time of the change. "What did this lesson say on
a date" and "what changed since" are queries over it. For the exact-text kinds, history is kept on the derived rows
(session blocks, log lines, journal entries and section entries), which change one at a time. The session log is
about 174 KB, so copying the whole file at every new line would fill the history with near-identical text.

### Dated facts

A dated fact has a subject, a predicate, a value, the date it became true, the date it stopped, and a source. It
lives in the `facts:` list of the lesson or reference that states it.

- **Closing.** When `ws fact set` writes a value that differs from the current one, it closes the old version's dates
  in the file, keeps it, and adds the new one. This works in both modes.
- **No overlap.** The database refuses two versions of one fact whose dates overlap. In files mode, the nightly
  linter reports any overlap that reached a file another way, so every file still loads.
- **Unknown start dates.** No date is ever invented for an existing memory. How an unknown start is stored is settled
  by a probe before the database is built.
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
- **Its details get a design pass before it is built:** which folders count, how sections keep their names across
  renames, how far back the first load goes, and how transcripts are matched to commits.

## Keeping files and database in step

The files and the database must always match, because the files are what every reader reads.

- **Before the cutover,** the files are the record. Each night the template pass puts directly edited lessons back
  into template form, and then `ws import` loads only the changed files into the database, one write-log line per
  changed row.
- **The reconcile function** (`ws reconcile`) starts at the cutover. It compares each memory file with the
  fingerprint of its last export. A file that differs was changed outside `ws`. Its change is first loaded as a
  proposed change, with a finding naming the file and the difference, and only then is the file restored from the
  database. The finding then decides whether the change is applied through `ws`. `ws` runs reconcile before
  rewriting a file, and a nightly run of reconcile covers every memory file.
- **The holding queue.** While the database is down, `ws` writes the file at once and holds the write in a local
  queue with the file's new fingerprint. When the database returns, one loader drains the queue in order, and
  reconcile recognises those files as `ws`'s own.
- **The lost-write check** runs every night from the cutover. Each database-mode write-log line must have its history
  row, each files-mode line its import line, and each history row its log line.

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
| Time questions | Git, `facts:` lists | History, dated facts |

- **A database beside the files** is files mode with a database copy loaded nightly. It exists to build and judge the
  database and its search before the cutover, and it changes nothing for readers.
- **`ws mode files`** drains the holding queue, runs reconcile, and stops writing the database. The files already
  hold everything, including links and every version of each dated fact.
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
- **The restore drill.** Once a week, a nightly job restores the last backup into a scratch database and compares
  it with the live one. A failed drill is a critical finding.
- **Schema changes are read and rehearsed.** Each change is a numbered migration that a person reads, applied first
  to a restored copy, then by `ws migrate`.

## On a teammate's machine

A teammate's machine runs files mode, and nothing changes for them until they choose database mode.

- **Team repos keep their memory as files in git.** A machine in database mode reads them from disk and never writes
  them.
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
| `executions/sweep_workstreams.py` | Closes workstreams |
| `executions/lesson_promotion.py` | Promotes lessons |
| `executions/memory_self_check.py` | Nightly memory linter |
| `executions/dream_journal.py` | Journal entries |
| `executions/agent_paths.py` | Finds memory folders |
| `executions/assemble_context.py` | Loads lessons for search |
| `skills/brief-subagent/search_memory.py` | Memory search |
| `skills/brief-subagent/build_subagent_brief.py` | Subagent briefs |
| `executions/recall_eval.py` | Measures recall |

The new parts it adds:

- **The memory schema** in LinkML, and the rules file generated from it, which `memory_validate.py` reads.
- **The memory templates**, and one renderer that writes a file from any template.
- **The database layer behind `ws`:** the tables, the import, the export, reconcile, the holding queue and its
  loader, and the numbered migrations.
- **The nightly jobs:** the lost-write check, the backup, the table dump and the restore drill.
- **Database search** behind `corpus()`, the embedding job, and the MCP wrapper.
- **The central-context history loader** and its query command.
