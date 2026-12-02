---
template: plan
version: 0.6.1
summary: "AI workspace knowledge plan, built in three efforts done in order. Effort 1 finishes context loading on today's files, so every session and subagent gets the right slice, and closes the project foundation. Effort 2 moves memory into Postgres 18 with search, history, valid time and Graphiti's other capabilities, behind a one-command switch back to files. Effort 3 adds LinkML ontologies linked to memory, with Jaime accepting every term."
created: 2026-11-28
last_updated: 2026-12-01
maintainer: rowan-anicca
status: draft
---

# One knowledge layer for the AI workspace, built in three efforts

**As built (2026-12-01).** The context assembler this plan mentions was built on 2026-11-30 and retired on 2026-12-01, with the start hooks it relied on. No hook now loads context. Identity, rules, domain catalogs and each domain's key lessons load through `CLAUDE.md` files and imports, and subagents are briefed by the `brief-subagent` skill. Wherever the plan says "assembler", read those routes. The step that moves the assembler to the database is open: what moves is the memory search and the key-lesson files that the routes above use. Current design: https://prez.prgn.ai/drafts/261128-context-loading-design.

## We build three things in order, finishing each before the next

The plan splits into three efforts. Each one is built, checked and closed before the next one starts, because each
depends on the one before it.

| Effort | What it gives | Done when |
|---|---|---|
| 1. Context everywhere | The right slice per session | Re-test matches design |
| 2. Memory in a database | Search, history, dates | Two weeks, nothing lost |
| 3. Ontologies | Checked terms and rules | Most terms accepted |

- **Effort 1 finishes the work of 11/26 to 11/28.** The project foundation gave every project the shared rules and
  its own memory. The context-loading design then said what each session and subagent should load. Effort 1 builds
  that design on today's files and closes out the foundation.
- **Effort 2 moves memory into Postgres.** Memory gains search by meaning, a record of when each fact changed, and
  the other things Graphiti does. Effort 1's assembler then reads the database instead of the files.
- **Effort 3 adds ontologies.** Each domain gets a checked file that says what its things are and which rules hold,
  and memories link to those terms. It needs Effort 2's database for the links and the search.

## Effort 1: Every session and subagent gets the context it needs

### Today the wrong things load in the wrong places

The context-loading design (https://prez.prgn.ai/drafts/261128-context-loading-design) measured what each kind of
session loads today. Three gaps matter most:

- **Rowan's whole memory index loads in every project.** It arrives through about 5,961 links into Claude Code's own
  memory feature, while the projects' own lessons stay nearly empty.
- **Subagents and long-run workers get no domain knowledge.** Roles and domains exist only inside the long-run
  harness, and there is no store of domain knowledge for anyone to draw on.
- **Some sessions miss the shared rules.** The nightly dream wake loads no shared core, and a worktree can load it
  twice or load my-lib's copy instead.

### Effort 1 is built in eight steps, on today's files

The step-by-step build sheet is `my-lib/runtime/deliverables/261129-effort1-build-sheet.md`.

1. **Test the eight Claude Code behaviours the design relies on.** Four of them have been seen only as names inside
   Claude Code's program and never run. Each test has a control that must fail. Each behaviour has a fallback in
   case it does not work.
2. **Build the assembler.** The assembler is one script that decides what each session or subagent loads. It
   decides by level, by the project, by the job and by the subject. It writes a daily record of what it gave each
   one, so the audit can check it. A subagent's memory comes in layers: a short pointer to what exists and how to
   search it, the best-matching memories as one line each, and full files only when its task needs them.
3. **Create the domain folders and the list of jobs.** A domain is a folder of context files about one subject, with
   a generated index. The first ones are billing, third-party data and brand design in team-lib, Magic: The Gathering
   in my-lib, Echo1 in ridecare-main, and mahjong in mahjong-card-db. The six jobs (plan, build, review, decide,
   audit, generic) become the tags for memories. Subject files move out of `context/indexed/` into their folders,
   and every reference to them is rewritten. A one-time pass then tags every existing memory with its job and
   domains, checked on a random sample before it is applied, since only 33 of 1,323 carry tags today.
4. **Teach the memory writers the new tags.** The debrief tags each new memory with its job and its domains. The
   memory write hook refuses a new memory whose tags name no real job or folder.
5. **Wire it in.** Session start and subagent start call the assembler. The long-run harness is wired in its own
   rebuild, which waits for this work. Claude Code's
   own memory feature is turned off in projects and workers, so Rowan's whole index stops loading there. The
   current identity hook retires in the same step.
6. **Extend the nightly audit.** It compares what actually loaded with the daily record. It flags untagged memories
   and projects that have sessions but no lessons. Each check has a test case that must fail.
7. **Re-run the measurements.** The eight situations the design measured are run again, plus a subagent given a job,
   an expertise and a domain. Any situation that loads something the design does not say is a fault to fix.
8. **Close out the project foundation.** The 11/27 build ledger left these calls for you, and step 8 rechecks each
   one before asking:
   - push or pull request for seven team repos whose adoption waits on a branch (aon-rfp-rag, buylist,
     create-etsy-toolkit-product, hackyourwords, prgn-play, ping and words), plus bidscout, which sits 61 commits
     behind its origin;
   - whether to adopt the published template mirror, ai-workspace-reference;
   - one unpushed one-mahjong commit;
   - how plain `claude -p` children stop loading the "Who I am" section of the output style.

### Effort 1 is done when the re-test matches the design

- Every situation in step 7 loads what the design says, and the nightly audit confirms it each night.
- Each foundation item in step 8 is decided or done. The foundation's two-week acceptance window, which began on
  11/27, has closed with no open fault.
- Nothing in Effort 1 needs a database. Memory stays in today's files.

## Effort 2: Memory moves into a database with search and history

### Grep cannot find a memory by meaning or by date

- **Search works only on shared words.** The memory audit counted 1,318 memories. Only 8% are visible in the index,
  and 65% have never been opened. Grep finds a memory only when the question uses the memory's own words.
- **Memories go unused when they are needed.** There are 35 recorded repeat misses where the memory existed, but no
  search ran at the moment it was needed.
- **Nothing records when a fact stopped being true.** A replaced lesson is marked "SUPERSEDED" in its summary text,
  93 times so far. Nothing can answer "what did we believe in August".
- **Hand-written files break.** The audit found 16 broken frontmatter blocks, 72 missing summaries and 89 files with
  no creation date.

### Memory moves into Postgres, and git keeps a copy

- **Memory moves into Postgres 18 on this machine.** Postgres is a database built for many writers at once. It has
  search by meaning (the pgvector extension) and dates built in.
- **One command, `ws`, writes every memory.** It checks each write before saving it and stamps the date, so the
  broken-file faults above cannot happen again.
- **Every memory is still a file in git.** `ws` also writes each memory as a markdown file in today's folders, and
  the nightly job commits them. Diffs, backups and a readable copy all stay.
- **Ontologies, context files, lenses and identity stay files.** They are definitions you review in git. The
  database only indexes them for search.
- **Files mode stays a permanent choice.** Anyone can keep memory in files, with `ws` still the one command. Files
  mode is the default for a new install.

### Effort 2 is built in seven steps

1. **Install Postgres and write the memory schema.** Install Postgres 18 and pgvector from the Arch packages. Write
   the memory schema in LinkML: the kinds of memory, their fields, the links between them and their dates. LinkML
   generates the database tables and the checks `ws` runs. Run those checks over every existing memory without
   changing anything. The list of files that fail becomes the migration's to-do list.
2. **Run the database beside the files.** Build the one-time import, the export back to files, a holding queue for
   writes made while the database is down, nightly backups and a weekly restore test. The files stay the record.
   This step passes when importing and then exporting reproduces the files exactly, and a restore from backup works.
3. **Build search.** A `recall` command searches by words, by meaning and along the links between memories, then
   merges the three rankings. The model that turns text into meaning vectors is picked from independent benchmarks
   of models that run on this machine, then confirmed on our own misses. This step passes when `recall` finds more
   of the 35 misses than grep does, with no more false alarms, and still answers the 15 questions of the August test.
4. **Surface memories at the moment of a claim.** Each memory about a situation gets a `cue:` line. Before a reply
   goes out, a check matches its claims against the cues and shows at most three memories. This step passes when
   more of the 35 misses surface at their moment, with at most one false alarm per session on average.
5. **Switch the record to the database.** `ws` becomes the only writer of memory, and the debrief writes through it.
   A hook refuses direct edits to memory files. The index, current-state, the dream wake and the assembler read the
   database. This step passes when their output on day one matches what the files produced the day before, and two
   weeks then pass with no lost write.
6. **Add history and the rest of what Graphiti does.** A history table keeps every change. Structured facts, such as
   a contract's mileage rate, carry the dates they were true, and a new value closes the old one. A replaced lesson
   points to the one that replaced it. One person's different names (David, David Roberts, DR) link to one record,
   and the dream wake writes summaries of clusters of related memories. This step passes when "what did we believe
   on a date" returns the right answer for a set of test facts, and a contradicting write closes the old version.
7. **Write install guides for other people.** `ws setup` and guides for Windows, macOS and Linux, in both modes. This
   step passes when a fresh Windows machine and a fresh Mac each install both modes and write a first memory, using
   only the guides.

### Every step can be undone with one command

- **Until step 5, nothing depends on the database.** The files stay the record, and the database runs beside them.
- **Switching back is one command.** `ws mode files` writes every memory out to files and points every reader back at
  them. It is rehearsed on a copy before step 5. It is also the command anyone uses to choose files mode.
- **Every step starts from a git tag and a database backup,** and the old file paths stay until step 5's two weeks
  have passed.
- **Teammates and the public repo see nothing until step 7.** The work happens on a team-lib branch and merges one
  step at a time, with your "push". Files mode stays the default everywhere except this machine.

### Effort 2 is done when two weeks pass with nothing lost

- Step 5's two weeks pass with no lost write, every held write loaded, and the nightly export matching the database.
- The weekly restore test passes every week, and steps 6 and 7 pass their tests.

## Effort 3: The workspace gains ontologies

### An ontology writes down what things are and which rules hold

- **A memory records what happened; an ontology records what things are.** For billing, that means what a contract,
  a charge or a claim is, which values are allowed, which rules hold, and which contract clause says so.
- **Each ontology is written in LinkML.** It is one YAML file of classes, fields, allowed values and rules. From it,
  LinkML generates the checks, the documentation, and the formal OWL and SHACL files that the checking tools test.
- **Sedgwick County's 2026 contract terms passed every check as LinkML data,** with each charge quoting its clause. A test file with an invented charge kind and an 837P billed
  per vehicle trip was refused, with both errors named.
- **LinkML is the only option that met every need at once.** It is plain text in git, and it holds meanings and
  rules as well as types. It still produces the formal checks, so nobody writes OWL by hand.
- **Each ontology covers one decision domain,** such as billing, scheduling or card valuation. It lives in that
  domain's folder from Effort 1.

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
| Build order | Three efforts, in order (11/29) |
| Record | Memory in Postgres, definitions in git |
| Memory mode | Files or database, permanent choice |
| This machine | Native Postgres 18.6, pgvector 0.8.7 |
| Template Postgres | Docker, native optional |
| Schema language | LinkML, from Effort 2 (11/29) |
| Team scope | Ontologies and central context |
| Embedding model | Best by research, confirmed locally |
| Term review | Jaime reviews every term |
| Graphiti | Capabilities rebuilt in Postgres |
| Rollback | One command, rehearsed |
| Team-lib, public repo | Files mode by default |
| Echo1 | Out of scope |
| RideCare ontology | When RideCare work resumes |

## Risks to watch

- **Effort 1: a session or subagent gets the wrong slice.** The daily record of what loaded, the nightly audit and the
  step 7 re-test catch it. Each Claude Code behaviour that fails its test has a fallback.
- **Effort 2: the database fails.** Postgres starts at boot, writes wait in the holding queue, readers fall back to
  the files, and the nightly backup and weekly restore test protect the data.
- **Effort 2: writes go around `ws`.** The hook refuses the edits it can see, and the nightly export check catches
  the rest.
- **Effort 2: a schema change breaks the data.** You read every change, and it is rehearsed on a restored copy first.
- **Effort 2: breaking what already works.** Ranking, the dream cycle and current-state have months of tuning
  behind them. Step 5 passes only if their output from the database matches their output from the files.
- **Effort 3: building more ontology than we use.** Ontologies stay narrow, terms come only from real work, and you
  accept every one.

## Reference, Effort 1: context loading

"Step 2.3" below means Effort 2, step 3. Effort 1's full design is its own document,
the context-loading design (https://prez.prgn.ai/drafts/261128-context-loading-design, source
`my-lib/runtime/deliverables/261128-context-loading-design.md`).

- **The design's build order** is the eight steps above, with step 8 added for the foundation close-out. The
  measured facts behind it are in `my-lib/runtime/.tmp/261128-context-design/FACTS.md`.
- **Already checked on 2026-11-28** (Claude Code 2.1.332): Agent-tool subagents see MCP tools, and the SubagentStart
  hook's `additionalContext` reaches the subagent. Step 1 still runs every probe, because a check of one setup
  does not prove the others.
- **Effort 2 changes one thing here.** At step 2.5 the assembler moves from reading files to reading the database,
  with the export files as its fallback. The slice rules stay the same.

## Reference, Effort 2: memory in Postgres

### This is the substrate step the memory roadmap planned

The memory system has a roadmap, `backlog/260712-memory-system-framework.md`, which splits the system into three
layers. Two of them are built; this plan delivers the third.

- **Policy** (what stays warm and what fades) is built: the two-strength score, spaced reinforcement, the importance
  floor and the bounded index.
- **Scheduler** (the nightly sleep) is built: the dream cycle at 3:47 AM, the deterministic linters, consolidation
  of short-term residue, meditation and the dream journal.
- **Substrate** (where facts live and how they are queried) is still markdown and grep. The roadmap planned Graphiti
  here (items G-1 to G-6) for semantic search, temporal validity, typed relations and shared multi-agent access.
  This plan delivers the same capabilities on Postgres.

The roadmap also recorded a correction this plan keeps. Temporal validity (a fact stopped being true) and decay (a
fact is still true but hard to reach) are different axes. The database adds validity; the two-strength decay policy
stays, running on the database instead of on frontmatter.

The project work of 11/26 to 11/28 belongs to the same system. The foundation build gave 22 projects their own
memory folders and lessons, and the context-loading design gave each instantiation a slice of memory by level,
function and domain. Both extended the memory system into project work that it had been missing. This plan gives
that extension its substrate and adds each project's ontology beside its memory.

### Everything the memory system does today carries over

| Capability | Today | In the knowledge layer |
|---|---|---|
| Tiers T0 to T4 | Files and lenses | T1, T2 in Postgres; T3, T4 files |
| Short-term facts, residue | Dated files | Records with a 7-day window |
| Two-strength ranking | Frontmatter fields | Events table, same formula |
| Importance floor | Frontmatter | Column |
| Hot index, archive | Generated MEMORY.md | Generated from the database |
| Read reinforcement | Read hook | Same hook, appends an event |
| Workstream lifecycle | T2 fields, current-state | Columns; same render |
| Dream linters | memory_self_check | Constraints plus export check |
| Consolidation, meditation | Dream wake | Same, reading the database |
| Lenses (T3) | Hook-matched files | Unchanged |
| People layer | Person memories | Person records, linked |
| Project memory | Project folders | Project scope, exported there |
| Level slicing | Planned assembler | Assembler reads the database |
| Promotion paths | By approval | Same, recorded as links |
| Dream journal, meditations | Files | Unchanged files |
| Transcripts, cold archive | Extracted files | Sources records point to |
| `[[links]]` between memories | Untyped, repaired nightly | Typed edges |
| Near-duplicate detection | Slug overlap | Plus embedding similarity |
| New band, pin, spacing | Rerank rules | Same rules |
| Reinforcement on edit and write | Hook on Read, Edit, Write | Same hook, event log |
| `functions:`, `domains:` tags | Write-hook check | Columns, checked by `ws` |
| 93 "SUPERSEDED" markers | Summary text | `supersedes` edges |
| Live-session skip in the dream | File times | Last write in the database |
| Install and verify scripts | team-lib executions | Extended for Postgres |

Lenses, identity and the always-on rules (T3 and T4) stay as files: they are definitions, loaded by trigger or
always. Memory (T1 and T2) moves to Postgres, so three behaviours change. Reads append to an events table instead of
rewriting each file's frontmatter. Writes go through `ws`. The memory files become a generated export, current
within moments of each write and committed nightly.

### The roadmap's open items map onto the steps

| Roadmap item | What it asked for | Step |
|---|---|---|
| G-1 | A substrate that beats grep | 2.2, 2.3 |
| G-2 | Writes into the new substrate | 2.5 |
| G-3 | Policy ported onto it | 2.5 |
| G-4 | Query tool during sessions | 2.3 |
| G-5 | Shared memory across agents | 2.5 |
| G-6 | Database-backed consolidation | 2.6 |
| P-2 | Tune the policy constants | After 2.5 |
| Discovery vs orientation | Separate recall from the index | 2.3 |
| In-the-moment capture | Capture rules as they occur | 3.4 |
| Recall in the moment | Cue triggers at the claim | 2.4 |
| Entity resolution (from 260403) | One entity, many names | 2.6 |
| Transcript ingestion (G-2) | Memory built from transcripts | Later |

Two measurements from that work set the bar for step 2.3:

- **The August recall baseline** answered 15 blind questions phrased in Jaime's words: 14 on a natural pass, 15
  on an exhaustive one. Body grep found all 15, and the auto-loaded index helped on one. Search must match that
  and cost less.
- **The 35 recorded repeat misses** are the harder test, because in each one no memory search
  ran at the moment the memory was needed.

### Postgres carries every capability in one place

#### The data model

- **Records:** one table per kind of thing (memory, term, rule, source), each with `scope`, `status`, provenance and
  full text. Memory rows are keyed by scope and record ID. Definition rows are keyed by repository and path, and load
  from each repository's main checkout.
- **Relations:** one typed edges table (`about`, `evidenced_by`, `becomes`, `supersedes`, `is_a`, `instance_of`,
  `same_as`), queried with recursive SQL. Apache AGE can add a graph query language later if plain SQL proves clumsy.
- **Valid time:** structured facts (terms, values, rules, such as a contract's mileage rate) carry when they were
  true. PG18 enforces that two versions of one fact never overlap (`WITHOUT OVERLAPS`, with the `btree_gist`
  extension). A fact is identified by its subject and predicate. Where the start date is unknown it stays empty, and
  no date is invented for existing memories.
- **Recorded time:** a trigger copies every changed memory row into a history table, so "what did we believe in
  August" is a query. The nightly export commits add a daily copy of that history to git.
- **Prose memories** version through `supersedes` links, the way lessons are replaced today.
- **Access state:** the read hook appends to a local event file under `~/.local/state/` in a few milliseconds and
  never waits on the database. A background loader moves the events into an events table, and the two-strength score
  is computed there. The nightly export writes each memory's policy fields, so the export alone can still rank.
- **Search:** a full-text column and embedding columns on every record. Long files are split into chunks before
  embedding, and each embedding records its model and version, so a model change triggers a re-embed of only what
  it covers.

#### Graphiti's capabilities, rebuilt in Postgres

| Graphiti does | We build | Step |
|---|---|---|
| Bi-temporal edges | Valid time plus history table | 2.6 |
| Invalidate on contradiction | Close the old version on write | 2.6 |
| Entity resolution | `same_as` edges, synonyms | 2.6 |
| Hybrid search | Full text, vectors, edges, fused | 2.3 |
| Community summaries | Dream-wake cluster records | 2.6 |
| Episodes | Sessions as sources | 2.6 |
| MCP server | `ws` as an MCP tool | 2.3 |
| LLM extraction from chat | Later, as proposals | Later |

- **Contradiction.** When `ws` writes a structured fact whose subject and predicate match a current fact with a
  different value, it closes the old version's valid time and links the two. For prose lessons, the dream wake looks
  for conflicting pairs and proposes a `supersedes` link for Jaime.
- **Entity resolution.** A term lists its synonyms ("David", "David Roberts", "DR"). The dream wake proposes `same_as`
  links where embeddings and names nearly match, and Jaime accepts them.
- **Hybrid search.** One query ranks by full text and by vectors, expands one hop along typed edges, and fuses the
  rankings by reciprocal rank (each result scores by its position in each list).

#### Semantic search is built and tuned on our own misses

A local embedding model keeps memory text on the machine, since memory holds client details. Step 2.3 picks it from
the research first: the best-ranked retrieval models on public benchmarks (such as the MTEB retrieval leaderboard)
that run on this machine's CPU, with independent results preferred over vendor claims. Our own replay set then
confirms the choice on our data.
The fusion weights between keyword and semantic ranking come from the same test. Without a model, search falls back
to full text alone.

#### One schema generates the rest

The LinkML meta-schema generates the Postgres tables, the JSON Schema the write command validates, the per-kind
documentation, and the OWL and SHACL for the ontology checks. Each project ontology is its own LinkML schema,
importing the universal ones. A schema change is a numbered SQL migration. A schema-diff tool (such as `pg-schema-diff`) compares
the Postgres schemas LinkML generates before and after the change and drafts it, since LinkML itself generates tables,
not migrations. Jaime reads it, and it is rehearsed on a copy restored from the last dump before `ws migrate` applies
it. Step 2.2 probes the diff tool.

#### One write command; nothing writes records around it

`ws` is the write command and MCP tool: `ws memory add`, `ws memory update`, `ws term propose`, `ws term accept`,
`ws relate`. Each write validates against the schema and scans for secrets and health data. It stamps the creation
time itself, which closes today's fault class: broken YAML, missing summaries and missing creation dates.

- **Field updates, not whole records.** `ws memory update` sets only the named fields, as a column update, so two
  writers changing different fields of one record (the debrief's helpers do this today) never undo each other.
- **The export follows each write.** After the row commits, `ws` refreshes that record's export file. Before it
  overwrites a file, it compares the file's hash with the hash of its own last export; if they differ, someone edited
  the file by hand, so `ws` keeps the file and raises a finding instead of overwriting it. The export also skips a
  file that already holds a newer version of the row, so two refreshes can never land out of order.
- **If the database is down,** `ws` appends the write to a local spool and writes the export file at the same time, so
  the fallback readers and the debrief's own checks see the lesson at once.
- **Writes stay in order.** While the spool holds anything, new writes join it instead of going to the database. One
  drainer loads it, in order, under a lock, when the database is back. Session start warns while anything waits.
- **Record files only.** The redirect hook refuses Write and Edit calls on memory record files (`<type>_*.md` and
  `short-term/`) with a message to use `ws`. It exempts everything else in the folder: `dream-journal/`,
  `session-log.md`, `MEMORY*.md`, `current-state*.md` and backup files. The probe on 2026-11-28 showed memory writes
  pass through the Write tool, so the hook sees them.
- **Writes the hook cannot see** (a script through Bash, a hand edit) are caught by the hash check above and by the
  nightly export check, which covers record files only and offers to load each edit it finds.
- **Team repositories keep files as memory's record.** In a team repo such as ridecare-main, `ws memory add` writes
  the file, the definitions loader reads it into the database, and the redirect hook exempts that folder.
- **One function validates everywhere:** `ws validate` is called by `ws`, by the definitions loader and by the nightly
  check, so the checks cannot drift apart.

### Data lives in Postgres; definitions live in git

#### Memory is written to Postgres and exported to git

- **The export layout is today's.** Core lessons export to `agents/rowan-anicca/memory/`, and a project's lessons to
  that project's `memory/` folder, as markdown with typed frontmatter. `MEMORY.md` and current-state are generated
  from the database.
- **The debrief and the nightly job commit the export,** so git keeps diffs, review, history and a portable copy, as
  it does today. Personal repositories push as usual; nothing goes to a team repository this way.
- **The export is never read back in,** except through the nightly check's offer to load a hand edit.
- **Branches never carry memory.** A pre-merge check refuses a merge that changes a personal project's `memory/`
  folder, so merging an old branch cannot write stale files over the export. From step 2.2, the debrief's
  `project_memory.sh` resolves the main checkout (the parent of `git rev-parse --git-common-dir`) instead of the
  worktree, so in either memory mode a lesson debriefed in a worktree lands where the project index is read.

#### Definitions stay files and load one way

- **Ontology schemas, domain context, lenses, identity and team-repo memory** are files in git, edited and reviewed
  there.
- **Context files keep every standard they have today.** Each file carries its YAML frontmatter (`template`,
  `version`, `summary`, `created`, `last_updated`, `maintainer`, and `load:` where the context-loading design uses it),
  lives in its folder by the directory map, and appears in that folder's generated `index.md` and in the registry. The
  version gate stamps versions at push, and the promotion rules decide what becomes a context file. The database
  only indexes them: their frontmatter becomes columns for search and slicing, and `ws validate` checks it on load,
  which adds a check without changing a convention.
- **They load into Postgres one way:** `recall` and the assembler check file times and hashes in the caller's
  definition folders before they answer, about a second for everything, and load what changed.
- **A nightly reconcile** loads every definition into a scratch database and compares it with the live one; any
  difference is a critical finding.

#### The database is critical, so it is protected

- **It starts by itself.** On this machine Postgres is the native Arch package, run as a systemd service that starts
  at boot. On a template install that uses Docker, a restart policy does the same. Session start runs `ws status`,
  which warns in the first message if the database is down or the spool is not empty.
- **Backups:** a nightly `pg_dump` to a git-ignored folder, kept for 30 days, beside the git export.
- **A restore drill:** once a week the dream cycle restores the last dump into a scratch database and compares it with
  the live one. A failed drill is a critical finding.
- **Nothing is lost while it is down:** writes spool with their export files, reads fall back to the export, and the
  assembler says which it used.
- **A machine with no database runs `memory_mode: files`,** today's behaviour: `ws` writes and validates the files
  directly, with no spool and no warning. `ws setup` says plainly which mode the machine is in.
- **Scripted failure tests** in step 2.2's gate, each of which must pass and must fail when broken: the database down
  during a write, a restore from dump, a hand edit to an export file, a definition changed in a worktree, and a
  migration rolled back.

#### Hosted Postgres later

If someone else comes to share this memory, `ws` points at one hosted Postgres (Neon offers PG18, pgvector and branches)
by changing its database address.

### Everyone gets it with one command

- **Setup:** `ws setup` starts Postgres 18 with pgvector in Docker by default, or uses a native install, creates the
  database, imports any existing memory files once, loads the definitions, and runs a health check. It extends the memory install and verify scripts that
  team-lib already ships to teammates, and it sets up any agent's home, not only Rowan's.
- **Prerequisites:** Docker or Postgres 18, Python, and Java 17 for the ontology reasoner (needed only where
  ontology checks run). The embedding model is optional; without it, search is full text only.
- **Security:** Postgres listens on `127.0.0.1` only (`listen_addresses` for a native install, the published port
  for Docker), and the health check fails if the port answers on any
  other address. The database password lives in the secrets file, and the nightly dump goes
  to a git-ignored folder, never into a repository.
- **One database per machine,** with scope on every row, so L1 can query across scopes and `recall` filters
  everyone else to their own.
- **The template** (the published ai-workspace reference) ships `ws setup` and an empty schema, so a new user's first
  debrief writes into it.

### Files mode and database mode are both permanent choices

Each person running the workspace chooses a memory mode and can keep it for good. Both are supported, documented and
tested on every change.

| Capability | Files mode | Database mode |
|---|---|---|
| Memory record | Typed files in git | Postgres |
| Writes | `ws`, validated | `ws`, validated |
| Install | Nothing extra | Postgres with pgvector |
| Search | Keyword (grep) | Keyword, semantic, links |
| Time questions | Git history | Valid time and history |
| Ontology checks | Yes | Yes |
| Subagent slices | From files | From the database |

- **`ws` is the one interface in both modes.** In files mode it validates and writes the typed files directly; in
  database mode it writes Postgres and the export. Skills, the debrief and the dream wake call `ws` and never need to
  know the mode.
- **Switching is one command, either way.** `ws mode postgres` imports the files and passes the first-day check;
  `ws mode files` runs a full export and switches back. The step 2.5 cutover and its rollback are this command,
  so the rollback gets exercised in ordinary use.
- **Both modes run in every test.** Each merge to team-lib runs the memory test suites and the clean-container
  install in files mode and in database mode.
- **Files mode is the default** for a fresh install, so a new user needs nothing beyond the workspace itself.

### Teammates and the public repo keep today's behaviour

Most of the memory system lives in team-lib, which teammates pull, and `publish_public_reference.py` publishes
team-lib to the public repository when run with `--apply`. So the build is isolated from both until it has proved
itself.

- **`memory_mode: files` is the default everywhere.** Files mode runs today's code paths unchanged. Only this machine
  sets `memory_mode: postgres`, in its own configuration, never in a team-lib default.
- **New code is new modules.** `ws`, the Postgres layer and the export are new files. Existing scripts (rerank, the
  memory linter, the dream cycle, current-state, the install scripts, the debrief skill) gain a branch on the mode,
  and their files-mode behaviour does not change.
- **Built on a team-lib branch** (`feat/knowledge-layer`), merged one step at a time. Each merge needs Jaime's
  go-ahead, as every team-lib push does, and must first pass three checks:
  - the existing memory test suites in files mode (`test_memory_ranking.py`, `test_memory_self_check.py`,
    `verify_memory_install.py`);
  - a fresh clone of team-lib installed in a clean container in files mode, the workspace's existing pristine-container
    test;
  - a git tag on main before the merge, so reverting it restores the previous state.
- **The public repository waits for step 2.7.** Until then the publisher's exclude list keeps the new modules out, and
  a dry run is checked before any `--apply`. After step 2.7's fresh-install gate, they publish with files mode still
  the default and setup documented.
- **Personal pieces stay personal.** The redirect hook, this machine's database settings and Rowan's memory paths are
  installed by `ws setup` on this machine only, through the existing personal-layer configuration.

### Each step ships behind a switch with a one-step rollback

Each step ships behind a mode switch in `ws` configuration, and every switch has a one-command rollback that has been
rehearsed before it is needed.

| Step | Switch | Rollback restores |
|---|---|---|
| 2.2 to 2.4 | Database beside files; read hook writes events | Read hook back to frontmatter |
| 2.5 | `memory_mode: postgres` | `memory_mode: files` |
| 3.4 | Term capture on | Capture off; proposals kept |

- **Until cutover, nothing depends on the database.** Steps 2.2 to 2.4 add it beside today's files, which stay the
  record. The one changed writer is the read hook, which logs events instead of rewriting frontmatter; rerank adds
  those events to the frontmatter values, so ranking stays live, and rollback switches the hook back.
- **The cutover is reversible because the export is current.** `ws` refreshes each record's export file on every
  write, so the files are never more than one write behind. `ws rollback` first runs a full export, links, end dates and the
  day's policy fields included, and drains the spool to it. Then it sets `memory_mode: files`, switches the assembler,
  rerank, current-state and the dream wake back to the files, turns off the redirect hook, and restores the debrief's
  file-writing instructions and postflight's commit list, which stay in the repository beside the new ones until the
  two-week gate passes. The pre-merge check on `memory/` stays on in both modes.
- **Going forward again** after a rollback reruns the one-time import, since writes made in files mode never reached
  the database, and passes step 2.5's first-day gate again.
- **Every step starts from a git tag and a database dump,** so code and data return to a known point together.
- **The rollback is rehearsed.** Step 2.5's gate includes running `ws rollback` on a copy and checking that
  `MEMORY.md`, current-state, a sample of assembler slices and every record's links come back identical.
- **No point of no return during the two-week gate.** The old file paths are deleted only after it passes.

#### Step details

- **Step 2.1, install and memory schema.** Install Postgres 18 and pgvector here from the Arch packages
  (`sudo pacman -S postgresql pgvector`, which Jaime runs). Write the LinkML meta-schema's memory part: memory kinds,
  relations, scopes and time. Run the validator on every existing memory, read-only. Gate: the validator runs on every
  memory file with every exception listed; that list is the migration's to-do list.
- **Step 2.2, database beside the files.** Build the one-time
  import of every memory file, the export, the definitions loader, the spool, backups, the restore drill, the
  pre-merge check on `memory/`, and the main-checkout fix to `project_memory.sh`. The read
  hook stops rewriting frontmatter here and writes events instead, and rerank adds the events to the frontmatter
  values, so ranking stays live while the files under test stop changing. Probe the
  schema-diff tool, and whether the redirect hook's refusal overrides `allow_memory_writes` and leads the model to
  `ws` rather than a Bash heredoc. Gate:
  importing the files and exporting them again reproduces them exactly, after normalization and leaving out the
  policy fields, the restore drill
  passes, and every failure scenario passes and fails as designed.
- **Step 2.3, search.** Full text, pgvector, edge expansion and fused ranking behind a scoped `recall` command, with its
  definition freshness check. First pull the in-the-moment sentence for each of the 35 recorded misses from its
  transcript, and add negative controls (sentences where no memory should surface). Fix the comparison first: grep
  means the August baseline's method (keyword grep over bodies), and `recall` is scored alone, top three, on the same
  35 sentences and 15 questions. Gate: `recall` finds more of the 35 than that grep, with no more false surfacings on
  the controls, and answers at least the 15 the baseline did.
- **Step 2.4, cue triggers.** The three lens fixes, a `cue:` line on situation memories, and a claim-moment check that matches
  a draft reply's verification sentences against cues and surfaces at most three memories. The Stop hook receives the
  reply's text and can block it, so Claude continues and amends the reply (checked 2026-11-28). In an interactive
  session the draft has usually been shown by then, so the check appends a correction; step 2.4 tests whether the
  `MessageDisplay` hook, which runs while text streams, can catch it earlier. Gate: on replay, more
  of the 35 surface at their moment, with false surfacings at most one per session on average across the replay set.
- **Step 2.5, cutover.** `ws` becomes the only writer of memory records. The session debrief's instructions and its
  postflight step are rewritten to write through `ws` (Subagent A and B by field update, the commit list from `ws`),
  and the redirect hook and the events table start here. The assembler, rerank, current-state and the dream wake read
  the database. Gate: on the first day, `MEMORY.md`, current-state and a sample of assembler slices match what the
  files produced the day before, and a rehearsed `ws rollback` returns them identical. Then two weeks with no lost
  write, every spooled write loaded, the nightly export matching the database, and the restore drill passing.
- **Step 2.6, history and Graphiti's other capabilities.** The history table and its trigger, valid time on
  structured facts, contradiction closing, `supersedes` edges for the 93 superseded memories, `same_as` edges and
  synonyms for people and organizations, sessions as sources, and dream-wake cluster records. Gate: point-in-time
  queries return the expected answer on a set of test facts, a contradicting write closes the old version and links
  the two, and the rollback export carries every link and `valid_to`.
- **Step 2.7, the template and install guides.** `ws setup`, the empty schema, and guides in the public repository for choosing a
  mode and installing database mode on Windows (Docker Desktop, or the native PostgreSQL installer with pgvector),
  macOS (Postgres.app or Homebrew, or Docker Desktop) and Linux (the distribution's packages). Gate: a fresh Windows
  machine and a fresh Mac each install in both modes and write a first memory by following the guides alone.
- **Effort 3's steps** take over the rest of v0.5's phase list. Step 3.1 is v0.5's phase 1 tool work: the version
  gate stamps `last_updated_on` in ontology files, and the index and registry builders read `summary` from
  `annotations:`, tested on the Sedgwick schema. Steps 3.4 and 3.5 are v0.5's phase 6: term capture in the debrief,
  cluster proposals in the dream wake and Jaime's acceptance, gated on 70% accepted over a month, with rejection
  reasons feeding the capture prompt.

The pieces built this month fold in. The context-loading assembler moves from files to the database at step 2.5, with
the export as its fallback. The nightly memory linter's checks become `ws validate` plus the export check. The LinkML
trial's check script becomes CI for project ontologies.

#### Every kind of subagent gets the right slice

Identity reaches subagents from files, as the context-loading design builds it. Memory slices, ontology terms and
`recall` now come from the database, and each has a rule so a subagent never gets another project's rows, stale rows
or nothing.

| Subagent | Memory slice | Ontology | `recall` |
|---|---|---|---|
| Agent tool, Rowan home | Inherited full index plus slice | Domain folders it loads | Core scope |
| Agent tool, project | Slice plus project index | Project's domains | Core plus project |
| `claude -p` child | Assembler slice | Its domains | Core plus its project |
| Long-run worker | Brief slot | Its domains | Core plus its project |
| Debrief helpers | Read and write | Propose at step 3.4 | Not needed |

- **The assembler reads the database,** and falls back to the export files when the database is down, saying so in
  the assembly record. It also supplies the project memory index in both memory modes, from step 2.2 on, which replaces
  the `@memory/MEMORY.md` import in each personal project's `CLAUDE.md`, so a worktree never loads the stale copy
  frozen on its branch, and a rollback never has to restore the import. Every worktree
  sees the same memory, and a lesson learned on one branch reaches the whole project at once.
- **Memory is never stale.** `ws` writes the database first, or the spool and the export file together when the
  database is down, so a lesson the parent wrote ten seconds before a spawn is visible to every reader.
- **Definitions are checked for freshness.** Before `recall` answers, it compares file times and hashes in the
  caller's definition folders (ontologies, domain context, team-repo memory) with the database and loads what
  changed. In a worktree, that worktree's own definition files win over the main checkout's.
- **`recall` is scoped to the caller.** By default it searches core plus the caller's project and the ontologies that
  project imports. Only L1 may pass `--all`. Each call's scope is logged beside the assembly record, so the audit
  that checks for cross-project leaks sees `recall` too.
- **When the database is down,** `recall` falls back to grep over the export files in the same scope and says so.
- **`recall` ships as a command run through Bash, with an MCP wrapper.** Agent-tool subagents see the parent's MCP
  tools (checked 2026-11-28). A `claude -p` child that loads only project settings does not see user-level MCP
  servers, so long-run workers use the command, or get the server passed with `--mcp-config`.
- **Subagents do not write.** A subagent returns term candidates in its report and the parent proposes them. The
  debrief's helpers are the one exception, as today, and write through `ws`. `ws term propose` drops a proposal
  identical to one already open, so parallel workers cannot flood the review page.
- **Long-run workers get no session-start hook,** so their brief builder runs `ws status` itself.

### Claude Code behaviours the plan relies on, checked

Checked on Claude Code 2.1.332 on 2026-11-28.

| Behaviour | Result |
|---|---|
| Agent subagents see MCP tools | Yes, all 322 |
| `claude -p`, project settings only | No user-level MCP servers |
| SubagentStart injects context | Yes, marker received |
| Stop hook gets the reply text | Yes, `last_assistant_message` |
| Stop hook can make Claude amend | Yes, one extra pass |
| Memory writes use the Write tool | Yes, hooks see them |

- **Probes:** `my-lib/runtime/.tmp/261128-platform-probe/` holds the hook scripts and logs.
- **Auto-memory's write path is undocumented.** The probe shows a memory write passing through the Write tool in this
  setup, where the workspace rules direct the path. It is worth re-checking after Claude Code updates.

## Reference, Effort 3: ontologies

### Memory records link to the ontology terms they use

#### Each kind of knowledge has its own record

- **A memory record** is dated experience with its Why: a lesson, a workstream, a reference, a person, a ruling. It
  can be superseded, and it is ranked by use.
- **An ontology term** is a class, a relation, a controlled value or a rule. A charge kind is a term, and so is "an
  837P is only for each client's transport". A term has a definition, a source and an acceptance by Jaime.

#### Three typed links connect memories and terms

- **`about`:** every memory names the terms it concerns. The lesson "Memorial's contract has no included miles" is
  about the term Contract (Memorial) and the term Included miles.
- **`evidenced_by`:** every term and rule names the memories, documents or contract clauses that support it.
- **`becomes`:** a lesson that proves to hold turns into a rule. The memory stays, marked superseded, pointing to the
  rule. The context-loading design's promotion path is recorded as this link.

With those links, "what do we know about Memorial's mileage" returns the contract term, the rule, and every lesson
that touched it, each with its date.

### Every project gets its own memory and its own ontology

| Scope | Memory (Postgres) | Definitions (git) | Export and files in |
|---|---|---|---|
| Core | Agent's lessons | Workspace ontology | agents, my-lib |
| Team | None | Ontologies, central context | team-lib |
| Project | Project lessons | Project ontology | the project repo |

- **Core** is an agent's cross-project experience (Rowan's today, any agent's on another machine), plus the
  workspace's own ontology: functions, domains, memory kinds and the meta-schema itself.
- **Team** holds ontologies more than one project uses: billing and claims concepts, people and organizations,
  mappings to standard code sets such as FHIR and X12. Team scope holds ontologies and central domain context; it holds no lessons.
- **Project** holds what is true only there. RideCare's billing ontology lives in ridecare-main; Deckwright's card
  ontology lives in deckwright.

Scope comes from where a record belongs, as the context-loading design says: a project's lessons export to that
project's `memory/` folder, and core lessons to the agent's. An ontology lives inside its domain's context folder
(`context/domains/<domain>/ontology/`), in the project or in team-lib, so its domain is known without a tag and the
domain's generated `index.md` lists it. No scope or domain tag is written by hand. Team repositories shared with other people (ridecare-main, team-lib) keep
their project memory as files, which the database reads one way, because git is how people share them. A project ontology imports the
universal ones it uses, and a project term moves to team scope when a second project needs it.

The levels slice exactly as the context-loading design specifies:

| Pool | L1 | L2 in Rowan's homes | L2 in a project | L3 |
|---|---|---|---|---|
| Core memory | All | All | Project's domains, importance 8+ | Function and domains, importance 8+ |
| Project memory | Any, on demand | None | All | All |
| Ontology | All | Core and team | Project plus its imports | Its domain folders |

#### Ontology joins the existing promotion paths

The context-loading design sends a lesson that proves to hold to one of five homes. Ontology becomes a sixth, for
knowledge that is structured.

| The lesson is | It moves to |
|---|---|
| A method | A skill, or a directive that orchestrates skills |
| Prose true about a domain | A domain context file |
| A term, a value or a rule | The domain's ontology |
| A situational rule | A Rowan lens |
| A rule for one project | The project lens |
| A rule for every project | The shared core |

Domain context files and lenses cite ontology terms by ID instead of restating them. When a lens and a term
disagree, the term is the definition, and the nightly lint reports the lens.

### Ontologies grow as work happens, the way memories do

#### Terms enter as proposals with a source

- **During work,** the session that meets a new term or rule records it through the write command as `proposed`
  (subagents return it to their parent instead), with
  the clause, file or conversation it came from.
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

Each domain's ontology lives in its domain context folder, in the project or in team-lib:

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
- **Frontmatter discipline holds, mapped into LinkML.** LinkML rejects unknown top-level keys, which was tested on
  2026-11-29: `template`, `summary` and `maintainer` at the top level fail validation. So the schema carries
  LinkML's own `id`, `title`, `description`, `version`, `created_on`, `last_updated_on` and `status`, and our
  remaining fields (`template: ontology`, `summary`, `maintainer`) under its `annotations:` block, which validates.
- **Data and example files** carry the same fields in a `meta:` block that the meta-schema defines, so the frontmatter
  is itself typed and checked.
- **`ws validate` requires them,** and the index and registry builders read them, so an ontology appears in its
  domain's `index.md` like every other file.
- **Memory records keep their frontmatter in the export files,** now generated from typed columns, so every field is
  present and valid by construction. The export also writes each record's outgoing links (`about`, `supersedes`,
  `becomes`, `same_as`) and its `valid_to` into its frontmatter, so the files can stand alone after a rollback. The
  history table stays in the database and in the nightly dumps; the committed exports keep a daily copy in git.

#### Narrow ontologies, per decision domain

A universal ontology of everything fails, because meaning depends on the decision being made. Each ontology covers
one decision domain (billing, scheduling, card valuation), and universal ontologies hold only what several domains
share.

## The evidence behind the plan

- **The memory audit** measured 1,318 memories, 8% visible in the index, 65% never opened, and no structured
  supersession. Grep finds a memory only when the query shares its words. Today's fixes found 16 broken YAML
  frontmatters, 72 missing summaries, a symlink loop, and 89 files with no creation date. A validated write path
  prevents all of these.
- **The ontology assessment** recommended LinkML compiled to Postgres, JSON Schema, OWL and SHACL, and tested that
  chain on the Sedgwick contract: every check passed and caught its planted error.
- **The database research** found Postgres the only candidate built for many concurrent writers, with temporal
  constraints native in PG18, pgvector for vectors, and the widest use among agent-memory systems (Letta, Mem0,
  Cognee's single-Postgres mode). Dolt has native diffs but beta vectors; Doltgres reached 1.0 in August and is worth
  revisiting in 2027.
- **Supersession is the open problem StateMemBench (arXiv 2608.19652) measured:** most memory systems return a
  replaced fact. Valid-time columns and `supersedes` edges record each replacement explicitly.

## Sources

- [Memory audit, draft v0.2](https://prez.prgn.ai/drafts/261128-memory-system-audit)
- [Ontology assessment, draft v0.3](https://prez.prgn.ai/drafts/261128-ontology-documentation-assessment)
- [Context-loading design, v0.3.2](https://prez.prgn.ai/drafts/261128-context-loading-design)
- [Project foundation plan, v0.4](https://prez.prgn.ai/drafts/261126-project-foundation-plan)
- Memory system roadmap: `my-lib/backlog/260712-memory-system-framework.md`
- Original substrate plan: `my-lib/backlog/260403-memory-infrastructure-v2.md`
- Recall baseline: `my-lib/backlog/260808-recall-failure-baseline.md`
- [PostgreSQL 18 release](https://postgresql.org/about/news/postgresql-18-released-3142/)
- [PG18 temporal constraints](https://neon.com/postgresql/18/temporal-constraints)
- [Doltgres 1.0](https://dolthub.com/blog/2026-08-06-doltgres-1-0/)
- [StateMemBench](https://arxiv.org/abs/2608.19652)
- [LinkML generators](https://linkml.io/linkml/generators/index.html)
