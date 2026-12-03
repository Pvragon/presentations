---
template: plan
version: 0.4.1
summary: "How the AI workspace's memory works once Postgres holds it: what the new memory system adds (search by meaning, a history of every change, dated facts, central context over time, typed links), what the ws workspace command is and does, what is stored where, the memory templates, and how writing, reading, search, time, file sync, modes and protection work. The design companion to the knowledge-layer plan."
created: 2026-12-02
last_updated: 2026-12-02
maintainer: rowan-anicca
status: draft
---

# How memory works in the database

An agent in the ai-workspace keeps what it learns as memory: lessons, recent events, a session log, a dream journal
and the sections of a current-state page. In this design those memories also live in a Postgres database, which
answers questions about meaning, time and connections that files cannot. The files stay what every reader reads. The
build order and each step's checks are in the [knowledge-layer plan](https://prez.prgn.ai/drafts/261128-knowledge-layer-plan),
and how an agent gets its starting context is in the
[context-loading design](https://prez.prgn.ai/pvragon/261128-context-loading-design).

**Paused (Jaime, 2026-12-02).** The memory database waits until every file kind has a template and the ontology and
logic layers are piloted, because the memory corpus is about to change shape.

Today memory runs in files mode, and `ws` has five lesson operations and `validate`. The database, the other `ws`
operations, the templates and the new search are designed and not yet built.

## Design summary

- **A machine runs memory in one of three states.** In files mode, the files are the record and no database exists.
  With a database beside the files, the files are still the record and a nightly import keeps a database copy for
  trials. In database mode, Postgres is the record and every memory is a row.
- **`ws` is the one program that writes memory.** It checks and logs every write, and in database mode writes the row
  and the file together. Until the cutover, agents may also edit lessons directly, under a check.
- **Readers read the files in every state.** In database mode each file is written from its row.
- **The new system adds** search by meaning, a history of every change, facts with the dates they held, links
  followed several steps out, and a history of the workspace's own rules.
- **Files mode stays a permanent choice,** and the default for a new install and for teammates. Switching either way
  is one command and loses nothing.

## Glossary

- **Memory:** a record in a memory folder, of one of five record kinds: lessons, recent-event day files, the session log,
  dream-journal entries and current-state sections.
- **Lesson:** a lasting topic file such as `feedback_prez-new-page-always-push.md`, named with a type prefix such as
  `feedback_`, `project_`, `reference_`, `user_` or `process_`.
- **Recent events:** the dated memories of what happened: the day files in `short-term/`, the session log
  (`session-log.md`, a line per finished session) and the dream journal (`dream-journal/`, an entry per dream wake).
  They are only added to and archived.
- **current-state:** `current-state.md`, the page of what is in flight, handed off, blocked and decided, generated
  from the lessons' workstream fields (such as `status`, `resolves_when`, `resume_via`) and its section files.
- **Debrief:** the end-of-session routine that writes the session's lessons and recent events.
- **Dream wake:** the nightly unattended session that turns recent events into lessons, checks memory and writes the
  dream journal.
- **Central context:** everything an agent loads that is not memory: rules files, identity, skills, context files
  and, later, ontologies (files that define a domain's terms and rules). Its record is git.
- **Template:** the definition of one kind of file: its frontmatter fields, their order and formats, the required
  fields and the body sections.
- **LinkML:** a schema language kept as one YAML file, used for the memory schema.
- **`ws`:** the workspace command, the AI workspace's general command-line tool (`team-lib/executions/ws.py`).
- **Files mode, database mode:** whether the files or Postgres hold the record on a machine.
- **Cutover:** the switch from files mode to database mode, made with `ws mode postgres`.
- **Export, import:** writing a file from its database row; loading files into the database.
- **Write guard:** a check that runs before Claude Code's Edit and Write tools change a memory file, and can refuse
  the change.
- **Reconcile:** the function that finds a memory file changed outside `ws`, records the change and restores the file
  from the database.
- **Holding queue:** a local list of writes made while the database was down, loaded when it returns.
- **Write log:** `runtime/state/memory-writes.jsonl` in the agent's folder, a line per `ws` write.
- **Read history:** `runtime/state/memory-access.json`, how often and how recently each lesson was read, updated by
  a nightly fold of the session transcripts.
- **Embedding:** a list of numbers a language model makes from a text, so that texts with similar meanings get
  similar numbers. **pgvector** is the Postgres extension that stores embeddings and finds the nearest ones.
- **Valid time:** the dates a fact was true, kept apart from the date it was recorded.
- **Finding:** an item on the nightly findings list. A nightly repair session fixes the mechanical ones and leaves the
  rest for a person.

## What the new memory system adds

The new system answers what a memory means, what it said before, when a fact held, and how memories connect. Some of
this needs the database; the rest comes from the redesigned files and `ws`, and works in files mode too.

### Search by meaning

An agent finds a lesson whose words differ from the task's. Today's search ranks by shared words, widened by each
lesson's `aka:` list of everyday words, so a task phrased otherwise misses the lesson. A task that says "the sticker
sheet prints off-center" shares almost no distinctive word with the lesson about "OL5400 label stock drifts", though
the meanings are close.

A local model embeds each lesson's summary, `aka:` list and body, and pgvector finds the lessons nearest the task.
These merge with the word ranking and with the lessons the best results link to (see "Search"). Needs the database.

### A history of every change

An agent asks what a lesson said on a past date, or what changed since: "What did the client-invoicing lesson say on
1 November, and what has changed in it since?" Files show only their present text, and git answers only for someone
who knows which file to look in. A database trigger copies every changed row into a history table; for dates before
the first load, the answer comes from git. Needs the database.

### Dated facts

An agent asks what was true on a date: "What mileage rate did the Acme contract carry in July?" returns the July
value and its source, even after a later contract changed it. A structured fact is stored with the dates it held, and
a new value closes the old one, so memory never holds two current answers. The lesson's `facts:` list keeps every
version in both modes. The database adds a constraint that refuses overlapping versions and answers date questions
across all memory at once (see "Time").

### Central context over time

An agent knows that a rule said one thing, changed on a date, and why: "What did the push rule say on 1 November,
when did it change, and which session changed it?" Git holds every version but links no change to the session and
lesson that caused it. The database keeps a read-only copy of that history, per section, linked to the session that
made each change (see "Central context over time"). Needs the database.

### Typed links

An agent follows how memories connect, several steps out. "What replaced this lesson, and which sessions was its
replacement built from?" follows a `supersedes` link, then `consolidated_from` links. Today a lesson can only link to
another with an untyped `[[name]]` in its body.

| Link type | Means | Written in |
|---|---|---|
| `supersedes` | Replaced by another | `superseded_by:` |
| `becomes` | Became a tool or rule | `promoted_to:` |
| `consolidated_from` | Built from recent events | `links:` |
| `same_as` | Same person or company | `links:` |
| Untyped | Today's `[[links]]` | Body |

A link points at a memory by file name, or at a day file's session block by date and session. `about` and
`evidenced_by` will link memories to ontology terms once ontologies exist. All links live in the files in both modes;
the database holds them in one table and follows them several steps in one query.

### One identity per person or company

"Sam", "Sam Rivera" and "SR" resolve to one identity, so a question about one name reaches memories filed under the
others. The memories about one person or company carry `same_as` links and a list of their names, and the dream wake
proposes links where names and meanings nearly match. The links work in both modes; the database follows them in one
query. Where the list of names lives is settled when this part is built.

### Replaced lessons recorded once

An agent never receives a replaced lesson as current. A replacement, written three ways today, gets one encoding in
both modes (`status: superseded`, `superseded_by:`), which the database loads as a `supersedes` link. A lesson that
became a tool's behaviour carries `promoted_to:`, loaded as a `becomes` link.

### Sessions as sources

An agent sees which session a memory came from and what else that session learned. Each write-log line names its
session when it runs inside one. Cron jobs have none, so a lesson the dream wake builds carries `consolidated_from`
links to the session blocks it drew on. The database joins these in one query.

### Cluster summaries

The dream wake groups lessons that keep touching one subject and writes a summary for each group, linked to its
members, so an agent can read one summary instead of each lesson. The summary's record form is settled when this part
is built.

### Questions across all memory

Every row carries its scope (the agent, or one project), so one database query can span the agent's memories and
every project's, or keep to one. Needs the database. Search keeps today's default scope: the agent's lessons plus the
project folders it is given.

### Write integrity

No write is lost, and every write can be traced. `ws` checks and logs each write in every mode; a teammate's machine,
with no agent folder, skips the log. In database mode each write also runs in a transaction, leaves a history row,
and waits in a queue if the database is down. A nightly lost-write check matches the log against the history (see
"Keeping files and database in step").

### Graphiti's capabilities, rebuilt in Postgres

Graphiti is an open-source memory system for AI agents. Its capabilities are built here in Postgres, beside the
existing files.

| Graphiti does | Built here as | Section |
|---|---|---|
| Two time axes | History, dated facts | Time |
| Close a contradicted fact | Close on write | Time |
| One entity, many names | `same_as` links | One identity |
| Hybrid search | Words, meaning, links | Search |
| Community summaries | Cluster summaries | Cluster summaries |
| Episodes | Sessions as sources | Sessions as sources |
| Memory from conversations | Transcript proposals | Planned next |

## The parts at a glance

Agents and skills write memory only through `ws`. In database mode `ws` writes Postgres, then the memory file. Every
reader reads the files, and search also asks Postgres for what files cannot answer.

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

- **Agents, skills, the debrief and the dream wake** decide what to remember and call `ws`.
- **`ws`** checks each write, writes the row and the file under one lock, and logs it.
- **Postgres** holds a table per record kind, plus links, dated facts, history, a read-history copy, embeddings and
  central-context history.
- **The memory files** keep today's folders and names: `agents/<name>/memory/` for the agent, `memory/` in each
  project.
- **Readers** are the memory index (`MEMORY.md`), current-state, each domain's key-lesson file (the top lessons for
  one subject, imported by projects that declare it), the dream wake, and agents opening a lesson.
- **`search_memory.py`** (`team-lib/skills/brief-subagent/search_memory.py`) is the one memory search.
- **Nightly jobs** back up the database to a local folder, dump the history, links and facts tables as sorted text to
  a private git repo, and check that no write was lost. A weekly restore drill proves the backup works.
- **Git** keeps the memory files and the table dumps. The debrief commits the memory its session wrote; the nightly
  jobs commit their own outputs.

## `ws`, the workspace command

`ws` is the AI workspace's general command-line tool. Its subcommands name what they act on: `ws memory update`
changes a lesson, `ws mode` switches modes. Memory is its first job.

### Why `ws` exists

Memory has one writer so that every write is checked, logged and handled the same way in every mode. When eleven
programs edited lesson files in place, each with its own idea of the format, fields were lost and files broke. With
one writer, the database sits behind `ws` and no other program notices.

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

The five `ws memory` operations and `ws validate`, which checks lessons only, exist today. The rest come with this
design, and every write operation runs in both modes. Programs can also call the `memory_edit` library function to
make several changes to one lesson in one write.

### How `ws` writes

1. **Lock.** `ws` takes the memory folder's `.access-lock`, which the ranking and lesson promotion also take.
2. **Re-read** the file inside the lock, so a write made a moment earlier is never undone.
3. **Reconcile.** In database mode, check that the file still matches its last export, and capture any change made
   outside `ws` before touching it.
4. **Change only what was named.** Every other field and the body stay byte for byte, so two writers changing
   different fields of one lesson never undo each other.
5. **Validate.** `memory_validate.py` checks the result against its kind's rules and refuses a problem the write adds.
6. **Write.** In database mode the row is written in a transaction, then the file; in files mode the file is the
   record. The file is replaced in one step, so no reader sees half a file.
7. **Log** a line with the time, session, file, operation, fields and mode.

`ws status` runs at the start of every `ws` command and in the nightly workspace audit. A problem it finds becomes a
finding, shown in the always-on assistant pane, a terminal kept open on the user's desktop.

## What is stored, and where

Each of the five record kinds has a file form and a table.

| Record kind | File | Stored as |
|---|---|---|
| Lesson | `<type>_<slug>.md` | Fields, body |
| Day file | `short-term/YYMMDD-*.md` | Exact text |
| Session log | `session-log.md` | Exact text |
| Journal entry | `dream-journal/*.md` | Exact text |
| State section | `state/<section>.md` | Exact text |

- **Keys.** Every record row is keyed by its scope (the agent, or one project) and its file name.
- **Lessons** store each frontmatter field as a column and the body as text; rare fields share one extra-fields
  column. Since the file is built from its fields, exporting a lesson gives back its file exactly.
- **Exact-text kinds** have derived rows, so their parts can be queried one by one: day-file session blocks and log
  lines are keyed by date, kind and session.
- **Archives** (`short-term/_archive/`, `session-log-archive.md`, `dream-journal/_archive/`,
  `current-state-archive.md`) belong to their kind and are only appended to, through `ws` archive operations.
- **current-state sections** (Blockers, Recent Decisions, Notes) each get a file in `memory/state/`, changed one entry
  at a time.
- **Links and dated facts** live in lessons as `links:` and `facts:` lists, and each has its own table.
- **Reconcile covers these five kinds** and nothing else.

### Tables beside the records

| Table | Holds | Written by |
|---|---|---|
| Links | Typed links | `ws` |
| Dated facts | Facts, valid dates | `ws fact set` |
| History | Earlier row versions | A trigger |
| Read history | Copy of read counts | Nightly load |
| Embeddings | Meaning vectors | Embedding job |
| Central context | Rule versions | Nightly load |

The tables are written by hand, because LinkML cannot generate pgvector columns or a constraint that refuses
overlapping dates. A test checks them against the memory schema.

### Generated files in memory folders

A memory folder also holds files built from memories: the memory index (`MEMORY.md`, `MEMORY-archive.md`),
`current-state.md`, the key-lesson files in `indexes/`, `seeded.yaml` (written by the tool that sets up long
automated jobs) and backups. They have no rows, `ws` never writes them, and reconcile leaves them alone.

### Central context stays in git

Rules, identity, skills and context files are definitions, reviewed in git and written by their own tools, never by
anything that writes memory. The database keeps only a read-only copy of their history.

## Templates

Lessons, day files and current-state sections each follow a template. The session log and the dream journal keep
today's forms.

- **Lessons** have a template per type (feedback, project, reference, user, process), sharing fields and differing in
  required fields and body sections. `ws` writes every lesson file from its fields in template order, so file and row
  cannot disagree.
- **Day files** have a header and a block per session under a `## HH:MM — <session>` heading. `ws short-term add`
  creates a missing day file from its template.
- **current-state sections** hold an entry per line, in the order, caps and pins the renderer applies.
- **Exact-text kinds** are checked against their form and stored as given.

### The lesson template

A lesson file is its frontmatter fields in the template's order, then its body.

- **Fields:** `name`, `summary` ("When you <situation>, <do this>, because <reason>"), `aka` (everyday words),
  `functions` and `domains` (the jobs and subjects it serves), `type`, `status`, `superseded_by`, `promoted_to`,
  `retired_target`, `importance`, `pin`, `created`, `last_updated`, `last_touched`, `maintainer`, `tags`, the
  workstream fields (`resolves_when`, `resume_via`, `close_signal`, `dormant_since`), the current-state fields
  (`cs_section`, `cs_headline`), `originSessionId`, `links` and `facts`. Unnamed fields follow in name order. The
  template review settles the fields left from older formats (`version`, `description`, `status_source`).
- **Formats:** one quoting style. A date stays a date (`2026-12-01`); a date with a time takes the form
  `2026-09-15T10:35:00Z`. `type` is the only field allowed under `metadata:`, where Claude Code's memory format reads
  it. Most lessons carry `type` at the top level today, some also under `metadata:`; the template review sets one form.
- **Body sections** are named by the template, starting with a `**Why:**` line. `ws` refuses a write that removes or
  breaks one, but never fails an older lesson for a section it never had.
- **Comments** in frontmatter move into a named body section, since a file built from fields cannot carry them.

### How a template is enforced

The memory schema, in LinkML, defines the record kinds, fields, templates and file forms. A build step turns it into a
committed rules file that `memory_validate.py` reads, so `ws`, the write guard and the nightly linter
(`memory_self_check.py`) enforce one definition. `memory_validate.py` checks each write against the template its kind
names, so no file is held to another kind's rules. Before the cutover, a nightly pass puts any directly edited lesson
back into template form through `ws`, keeping every value.

Every other kind of file the workspace writes (briefs, handoffs, context files and more) also gets a template, on the
same renderer and validator, in this same effort.

## Writing a memory

In database mode a write lands in Postgres first, in a transaction, and the file follows under the same lock. If the
database is down, the file is still written and the write waits in the holding queue.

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

- **current-state entries change one at a time.** Each `ws state` operation re-reads the section inside the lock,
  skips a duplicate, and applies the caps, pruning and pins in the same write, so two debriefs that finish together
  both keep their notes.
- **Recent events are only added or archived:** `ws short-term add`, `ws log add` and `ws journal add` add a block, a
  line or an entry.

### Who may write a memory file

- **Before the cutover,** agents may still edit lessons with the Edit and Write tools. The write guard refuses only a
  problem the edit adds, such as a broken field.
- **After the cutover,** only `ws` writes memory files. The write guard refuses an agent's direct edit and names the
  `ws` command to use.
- **Edits the guard cannot see,** such as a shell command, a person's edit in an editor or a `git revert`, are caught
  by reconcile.

## Reading memory

Every reader reads the files, in every mode.

- **The memory index** (`MEMORY.md`) loads at the start of the agent's sessions, at the same path and in the same
  format, ranking lessons by use and recency.
- **current-state.md** is built by a read-only renderer from the section files and the workstream fields.
- **Each domain's key-lesson file** is rebuilt nightly.
- **The dream wake and agents** open memory files with the Read tool.

### Read history

Read history stays in `memory-access.json` in every mode. Each night the fold reads the session transcripts and
counts every Read, Edit and Write of a lesson in the agent's own memory folder, updating its read count and strength
(how settled the habit of reading it is). The ranking scores a lesson from those two values, the time since its last
read and its importance floor. Project lessons get no read history. The database loads a copy of the table and
computes the same scores. Reads since the last fold come from the transcripts when asked, as in "what was read
today", and never change a score.

## Search

`search_memory.py` keeps its command line, flags, output and its one word ranker. In database mode it adds search by
meaning and along links, and merges the three result lists.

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

- **Words:** common words are dropped, each word is reduced to its stem and weighted by how rare it is, across memory
  and within each field.
- **Fields:** a match in the file name, summary or `aka:` list counts most, then tags, then the body.
- **Scope:** `--memory-dir` adds a project's lessons to the agent's. A project's own folder name counts no more than
  the weakest other word in the query.
- **Output:** each result's file path and full summary, so agents open lessons as today. Replaced lessons are left
  out.

### What the database adds

- **One switch in `corpus()`,** the function that loads every lesson row, which reads them from Postgres in the same
  shape. `rank()` stays the one word ranker. The brief builder (which writes subagents' briefs) and the recall eval
  (which measures whether agents find and use the right lesson) call both functions, so they change mode with it.
- **Meaning:** each lesson's summary, `aka:` list and body are embedded by a local model, long bodies in pieces. The
  task text is embedded the same way, and pgvector finds the nearest lessons.
- **Links:** a third list holds the lessons the best results link to, one step out.
- **Merging:** the three lists merge by reciprocal rank, scoring each lesson by its position in each list. The merge
  weights and the score cut-off are fitted on half of the recorded search queries, then judged on the other half and
  on four runs of the recall eval.
- **A tool form:** an MCP wrapper (a tool server Claude Code can call) returns the same list as the command.
- **Fallback:** without the model or the database, search falls back to the word ranking, then to the files-mode code,
  and says which it used.

A worktree's or team repo's memory is read from disk at query time. Central-context versions never join the lesson
rows, so they never change a lesson's ranking.

### Shadow first, then live

Until the cutover, database search runs in shadow on recorded queries while live searches use the files. It must
first match the word ranking exactly, then find every lesson today's search finds and more of the ones it misses,
within a speed limit set from today's search. `ws mode postgres` turns on database writes and database search
together, so search never reads a database that lags the files.

Whether an agent searches at all is set by the workspace rule that sends it to memory before it acts, covered in the
context-loading design.

## Time

Memory answers three separate questions about time.

| Question | Answered by | Applies to |
|---|---|---|
| When did it happen? | Date, session | Recent events |
| How reachable is it now? | Read-history score | Lessons |
| Is it still true? | Valid time, history | Facts, rules |

The three stay apart. Ranking never uses validity, and search never hides a lesson for being rarely read; only a
lesson marked replaced drops out of default results.

### The history table

A trigger copies every changed row into the history table with the time of the change, which answers "what did this
lesson say on a date" and "what changed since". For the exact-text kinds, history is kept on the derived rows
(session blocks, log lines, journal and section entries). The session log is about 174 KB, and copying all of it at
every new line would fill the history with near-identical text.

### Dated facts

A dated fact has a subject, a predicate, a value, a start date, an end date and a source, in the `facts:` list of the
lesson that states it.

- **Closing:** when `ws fact set` writes a value that differs from the current one, it closes the old version's dates
  in the file, keeps it, and adds the new one, in both modes.
- **No overlap:** the database refuses overlapping versions of one fact. In files mode, the nightly linter reports any
  overlap that reached a file another way, so every file still loads.
- **Unknown start dates:** no date is invented for an existing memory. A probe settles how an unknown start is stored
  before the database is built.
- **Conflicting lessons:** lessons are prose, so the dream wake finds lessons that contradict each other and proposes a
  `superseded_by:` for a person to approve.

### Central context over time

The database keeps a read-only copy of central context's history, so an agent can know what a rule said on a date,
when it changed, and why.

- **Git stays the record.** The database loads new commits nightly for the rules source, identity, skills, context
  files and, later, ontologies.
- **Versions are kept per section.** A rules file holds many rules, so each version is split by heading, and "rule X"
  is the section that states it.
- **Each change links to its cause.** Session transcripts record each `git commit` a session ran, linking a version to
  the session and its memories. A `Claude-Session` line in the commit message confirms the link where present. A
  lesson's `promoted_to:` links it to the version where it became a rule.
- **It has its own query command,** beside the memory history, so its text never joins lesson search.
- **A design pass comes first,** settling which folders count, how sections keep their names across renames, how far
  back the first load goes, and how transcripts are matched to commits.

## Keeping files and database in step

The files and the database must always match, because readers read the files.

- **Before the cutover,** the files are the record. Each night the template pass tidies directly edited lessons, then
  `ws import` loads only the changed files, with a write-log line per changed row.
- **Reconcile** (`ws reconcile`) starts at the cutover. It compares each memory file with the fingerprint of its last
  export. A file that differs was changed outside `ws`: the change is loaded as a proposed change, with a finding
  naming the file and the difference, and then the file is restored from the database. The finding decides whether
  the change is applied through `ws`. `ws` runs reconcile before rewriting a file, and a nightly run covers every
  memory file.
- **The holding queue.** While the database is down, `ws` writes the file at once and queues the write with the
  file's new fingerprint. When the database returns, one loader drains the queue in order, and reconcile recognises
  those files as `ws`'s own.
- **The lost-write check** runs nightly from the cutover. Each database-mode log line must have its history row, each
  files-mode line its import line, and each history row its log line.

## Modes and switching

Skills, the debrief and the dream wake call `ws` and never need to know the mode.

| Capability | Files mode | Database mode |
|---|---|---|
| Record | Files in git | Postgres |
| Writes | `ws` | `ws` |
| Memory files | The record | Written from rows |
| Readers | Files | Files |
| Install | Nothing extra | Postgres, pgvector |
| Search | Words | Words, meaning, links |
| Time questions | Git, `facts:` lists | History, dated facts |

- **A database beside the files** is files mode plus a database copy loaded nightly, used to build and judge the
  database and its search before the cutover. Readers see no change.
- **`ws mode files`** drains the holding queue, runs reconcile and stops writing the database. The files already hold
  everything, including links and every version of each dated fact.
- **`ws mode postgres`** loads the files into the existing database as a diff, keeping its history, and checks that a
  round trip from files to database and back changes nothing.
- **A rollback keeps the history.** Writes made in files mode during a rollback load as import lines when database
  mode returns.

## Protecting the database

The database holds the agent's whole memory on one machine.

- **It starts by itself** as a system service at boot.
- **It is private.** Postgres listens on its local socket only, and the health check fails if any network port
  answers. Connections use the operating system's user, so no password is stored.
- **Routine upgrades cannot stop it.** The Postgres and pgvector packages are held back from routine updates, because
  a new major version cannot start on the old data folder. Major upgrades follow a runbook, rehearsed on a restored
  copy.
- **Backups.** A full backup runs nightly to a folder git ignores, kept 30 days. The history, links and facts tables
  are dumped nightly as sorted text to a private git repo, so a diff shows which rows changed.
- **The restore drill.** Once a week a job restores the last backup into a scratch database and compares it with the
  live one. A failed drill is a critical finding.
- **Schema changes are read and rehearsed.** Each is a numbered migration a person reads, applied first to a restored
  copy, then by `ws migrate`.

## On a teammate's machine

A teammate's machine runs files mode until they choose otherwise. Team repos keep their memory as files in git, which
a machine in database mode reads from disk and never writes. A teammate's skills call the same `ws` commands, which
write files, and `ws setup` installs either mode, with guides for Windows, macOS and Linux.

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

- **The memory schema** in LinkML, and the rules file generated from it for `memory_validate.py`.
- **The memory templates**, and one renderer that writes a file from any template.
- **The database layer behind `ws`:** the tables, import, export, reconcile, the holding queue and its loader, and the
  numbered migrations.
- **The nightly jobs:** the lost-write check, the backup, the table dump and the restore drill.
- **Database search** behind `corpus()`, the embedding job and the MCP wrapper.
- **The central-context history loader** and its query command.
