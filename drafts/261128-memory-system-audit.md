---
template: assessment
version: 0.2.0
summary: "Audits Rowan's markdown memory system (1,318 files) against its 2026-04 design and the 2026 state of the art (Cognee, Mem0, Graphiti, Letta, basic-memory, Anthropic's memory). Recommends keeping markdown as the source of truth and adding a derived SQLite search index, structured supersession, cue triggers, semantic search gated on a replay test, and a typed memory model; recommends against a graph memory service. Covers the overlap with the ontology path."
created: 2026-11-28
last_updated: 2026-12-01
maintainer: rowan-anicca
status: draft
---

# Is our markdown memory still serving us?

**As built (2026-12-01).** The context assembler this audit mentions was built on 2026-11-30 and retired on 2026-12-01, with the start hooks it relied on. No hook now loads context. Identity, rules, domain catalogs and each domain's key lessons load through `CLAUDE.md` files and imports, and subagents are briefed by the `brief-subagent` skill. The recommendations below that mention the assembler now apply to the briefing skill's memory search. Current design: https://prez.prgn.ai/drafts/261128-context-loading-design.

## Keep the files and tiers, and replace grep with an index

The medium and the tiers stay: markdown files in git, the debrief and the dream wake. What fails is finding the
right file: the index can show only 8% of the corpus, grep finds a memory only when the query
shares its words, subagents need tag queries, nothing records which memory replaced which, and most repeat misses
happen when nothing links the current moment to a memory that exists. The recommendation has four parts, in order:

1. **Replace grep with a derived search index over the same files.** One SQLite file holds keyword search and the
   frontmatter fields as columns. Agents get a ranked `recall` tool, and the briefing skill's memory search can run on the same
   query. The markdown stays the record; the keyword index rebuilds from the files in about a second.
2. **Structured supersession.** `supersedes:` and `superseded_by:` fields, written by the debrief and the dream wake,
   so search returns the current lesson and hides the replaced one.
3. **Cue triggers.** A `cue:` line on each situation memory, written as the sentence I would be saying when I need
   it, matched at the moment of a claim. This targets the largest group of repeat misses.
4. **Add semantic search if it wins on our own misses.** Score keyword, semantic and fused ranking on the 35
   recorded repeat misses, and add vectors to the same SQLite file when semantic or fused ranking finds more of them
   at the same rate of false surfacings.

Separately from search, the storage model should become typed while the files stay markdown: named kinds of memory,
typed relations between them, and a schema that checks each write. The reasons are organization, portability and
ontology.

Do not move memory into Cognee, Mem0, Graphiti or Letta. No independent evidence shows a graph or vector memory
service beating well-organized files with search for an agent like ours, and each adds a second store with its own
extraction cost.

## The corpus grew past what the index can show

Measured on 2026-11-28 from `agents/rowan-anicca/memory/` by
`my-lib/runtime/.tmp/261128-memory-audit/count_memory_corpus.py`:

| Measure | Value |
|---|---|
| Topic memory files | 1,318 |
| Size of topic files | 6.69 MB |
| New files per month, Sep to Nov | 131 to 173 |
| Rows in the auto-loaded index | 106 (8%) |
| Rows only in the archive catalog | 1,211 |
| Files never opened | 860 (65%) |
| Files opened in the last 30 days | 93 |
| Project folders linked to this memory | 5,962 |
| Files with structured supersession | 0 |
| Files tagged with functions or domains | 33 |

The access counts came from a hook that counted file reads (as built, 2026-12-01: that hook is gone; a nightly pass counts reads and edits from the session transcripts into the access table, and one day of use produces 1,392 unique lesson tool calls, 504 of them outside eval runs). A memory found by grep and never opened counts as
unread. "Never opened" overstates how many memories go unused, though not by enough to change the picture.

Four hygiene faults:

- `memory/memory` is a symlink to its own parent folder. `grep -r` skips it, but any tool that follows symlinks
  recurses forever.
- 16 files have frontmatter that fails a YAML parse, so tools that parse it properly lose their fields.
- 72 files have no `summary:`, so their index rows are empty.
- 93 memories mark themselves replaced only by writing "SUPERSEDED" in their summary text (114 carry the word
  somewhere in the file).

## Search, slicing and supersession fail, and so does cueing

### Discovery depends on guessing the right words

The auto-loaded `MEMORY.md` holds 106 rows and stops at about 23,000 characters, near Claude Code's own load limit of
200 lines or 25 KB. Everything else is one grep away, and grep finds a memory only when the query shares its words.
The rerank keeps the index honest about what is used, but it cannot make the unused 92% findable.

### Subagent slicing needs a query layer

The context-loading design from earlier today has every instantiation load "rows tagged with the instance's
functions and domains, plus importance 8 and above". Today that means parsing 1,318 frontmatter blocks on each
start. Only 33 files carry the tags so far, and the 5,962 linked project folders each load the full index. The
design is right; it needs a fast, queryable view of the frontmatter.

### Nothing records which memory replaced which

The August 2026 StateMemBench paper (arXiv 2608.19652) measured that agents often answer from a superseded fact, and
that most memory systems score under 0.21 on current-state accuracy. Our corpus has no structured way to say that a
lesson was replaced. The rerank cannot demote a replaced memory that is still read often.

### Repeat misses happen at the moment of action

The recall-in-the-moment work (`project_recall-in-the-moment.md`, sits 1 to 3) classified 35 memories that recorded
a second or later miss. A blind reader put 3 as cued by a typed command, 8 as cued by a harness event and 24 as cued
by the situation, most often "I am about to say this passed". In most cases the memory existed and nothing linked
the moment to it. In three, a lens fired at the right moment and its text lacked the rule. A trigger at the moment
of the claim creates the missing link.

## The field has not shown that graphs or vectors beat files

| System | Store | Write path | For us |
|---|---|---|---|
| Cognee | Graph plus vectors | LLM extraction | Ontology grounding |
| Mem0 | Vectors, optional graph | LLM extraction | Second store |
| Zep, Graphiti | Temporal graph | LLM per write | Best supersession |
| Letta | Memory blocks, files | Agent edits | Closest model |
| basic-memory | Markdown plus SQLite | Explicit writes | Our shape |
| Claude Code | Markdown plus index | Agent writes | What we run |

- **Files held up in the one controlled comparison.** Letta's August 2025 test scored an agent with only file tools
  (grep, open, search) at 74.0% on the LoCoMo benchmark, against 68.5% for Mem0's published result then. Letta ran
  it, and Mem0 has since reported 92.5% on its own run.
- **Headline benchmark scores are not comparable.** The judge model and the handling of one LoCoMo category move
  results by ten points or more; Zep is reported anywhere from 71% to 95%.
- **Claude Code dropped embeddings for agentic search.** Its creator said early versions used embedding retrieval and
  switched to grep and file reads because it worked better in use and an index goes stale. No formal benchmark was
  given. Cline made the same choice; Cursor reports a 12.5% gain from adding semantic search to grep (vendor claim).
- **The benchmark closest to our work is MemoryArena** (ICML 2026), multi-session tasks where each step depends on
  earlier ones. Systems that saturate LoCoMo do poorly on it. Supersession, which StateMemBench measures, is the
  failure no system has solved.

Two systems have features worth borrowing:

- **Graphiti** stores when each fact was true and invalidates the old fact instead of overwriting it. That is the
  best supersession model available. Structured frontmatter fields give us the same behaviour without the
  graph database.
- **Cognee** can ground what it extracts against an OWL ontology, checking entity types against classes and
  subclasses. By default ungrounded entities still enter the graph; a strict mode drops them. I found no evidence
  that it builds the ontology for you. It suits turning documents into a graph, which is work for the ontology
  path.

## The April plan put Graphiti under the markdown

`backlog/260403-memory-infrastructure-v2.md` planned Graphiti over FalkorDB as a query layer under the markdown files:
episodes ingested by LLM extraction, hybrid search, validity windows, then MCP access and multi-agent sharing. Its
exit ramp was Cognee on embedded SQLite, LanceDB and Kuzu. Since then:

- **The markdown side kept working.** The tiers, the debrief, the workstream fields, current-state rendering, the
  importance floor and the rerank all shipped without a graph.
- **Kuzu, the exit ramp's embedded graph, was bought by Apple and archived in October 2025.**
- **The measured failures are discovery, slicing, supersession and cueing.** Graphiti addresses supersession and
  part of discovery. The plan kept the graph as a derived, rebuildable index, which was right. Its costs are an LLM
  extraction call on every write and a graph server to run.
- **The plan's own principle survives:** the markdown stays the record, and any database is derived from it.

So the recommendation keeps the plan's direction (a query layer under markdown) and swaps the engine for one with no
server, no per-write extraction cost and a rebuild that takes a fraction of a second.

## Four changes, in order, each with a test

### 1. Hybrid search replaces grep

A prototype (`my-lib/runtime/.tmp/261128-memory-audit/build_memory_fts.py`, with a self-check) indexed all 1,318
files in 0.94 seconds into a 12.0 MB file, using SQLite's built-in full-text search with stemming and a YAML parse of
each file's frontmatter. The rank of the memory each query was looking for:

| Query | Memory sought | Rank |
|---|---|---|
| email draft plain text wraps | never-plain-text-email | 1 |
| vault password locked | vaultwarden-cli-access | 1 |
| kill a background process by pattern | pkill-own-call | 2 |
| health check says ok but is it complete | liveness-check | 9 |
| about to say all checks pass verified | liveness-check | 34 |

Questions phrased in a memory's own words rank it first or second. The most-repeated lesson in the corpus
(liveness-check-is-not-a-completeness-check) ranks 9th for a question about health checks and 34th for the
sentence I would actually be writing when I need it. That second case is the cue problem: the words at the moment
of a claim are not the words the lesson was written in. Keyword search alone does not close that gap, and whether
semantic search does is the test in step 4.

The build:

- **Columns from frontmatter:** name, type, summary, importance, functions, domains, status, created, supersedes.
  The briefing skill's memory search becomes one SQL query.
- **A `recall` command and MCP tool:** ranked search over summaries and bodies, excluding superseded memories by
  default.
- **Safe under many sessions.** The build writes to a temporary file and renames it over the old one, so a reader
  never sees a missing or half-built index. The prototype already does this.
- **Fresh within a session.** `recall` compares file modification times with the index and re-indexes changed
  files first, so a memory a sibling session wrote a minute ago is found.
- **Location.** The database lives beside the memory folder and is ignored by git, since it is derived and
  rebuildable. It is treated like every other index here: for discovery, never truth (AGENTS.md Op #12).
- **Test:** the briefing search's output for a sample of tasks matches a slow grep-based reference exactly.

### 2. Supersession becomes two fields and a lint

`supersedes:` on the new memory and `superseded_by:` on the old one, both written by the debrief and the dream wake
when one lesson replaces another. The 93 text markers in summaries migrate by script. The rerank and `recall` hide superseded
memories unless asked. A lint fails when one side of the pair is missing. Test: StateMemBench-style cases built from
our own replaced lessons, checking that `recall` returns the current one.

### 3. Cue triggers reach the moment of a claim

From the recall work's own design candidates, now with an index to match against:

- **Lens content first.** Three repeat misses already have a lens that fires at the right moment and says nothing
  about them (sit 3). Each fix is one line in a lens, and lens edits wait on Jaime's approval.
- **A `cue:` field** on situation memories, written as the sentence I would be saying when I need the memory.
- **A claim-moment check** that matches a draft reply's verification sentences against `cue:` lines and surfaces at
  most three memories. Scored on hits and false surfacings per session, against the 35-case replay set.

### 4. Semantic search joins if it wins on our replay set

The 35 replay cases name the memory that should have surfaced but not the words in use at the time. The first job
is to pull, from each case's transcript, the sentence written at the moment of the miss (the recall work's planned
sit 4). Those sentences become the queries.

- **The test:** run each query through keyword, semantic and fused ranking, and score hits in the top three and
  false surfacings.
- **The decision:** add `sqlite-vec` and embeddings to the same SQLite file if semantic or fused ranking finds more
  of the 35 at the same false-surfacing rate. Otherwise the index stays keyword-only and needs no model.
- **The model:** a small local embedding model is the default. Memories carry RideCare and client details, so
  sending them to an API such as Gemini's is ruled out. A local model also needs an install, which needs approval.
- **The cost:** embedding 1,318 files on this machine's CPU takes minutes, against about a second for the keyword
  index, so embeddings refresh only for changed files.

The cue match in step 3 is where semantic search should help most, because the wording at the moment of a claim
varies the most.

### Hygiene, now

Remove the `memory/memory` symlink loop, repair the 16 files whose frontmatter fails a YAML parse, and backfill the
72 missing summaries.

### What this does not recommend

- A graph or vector memory service (Cognee, Mem0, Graphiti, Letta, Supermemory) as the store.
- Back-filling `functions:` and `domains:` on 1,285 older files in one pass. The design's plan stands: the dream wake
  tags a file when it next reads it.
- Changing the tier model. The tiers describe what memory is for; this changes only how it is found.

## Storage should change its model and keep its medium

Search fixes the capability gap. Organization, portability and ontology are the reasons to change storage, and they
point in two directions.

- **The model should become typed.** Memory already has an informal schema: `type`, `importance`, the workstream
  fields, `[[links]]` between files. The links say nothing about how two memories relate, and nothing checks the
  fields. A typed model would name the kinds (lesson, workstream, reference, person, ruling) and the relations
  (`supersedes`, `instance_of` a failure class, `applies_to` a function or domain, `evidenced_by` a session or
  file). A schema would then check every write.
- **The medium should stay markdown in git.** It is portable: Claude Code, Codex, Gemini,
  basic-memory and Cognee all read it without conversion. A teammate's machine gets it with `git clone`, and every
  change is reviewable as a diff. A database as the record would give up review and diffs for no capability we
  lack.
- **The derived SQLite file holds the typed graph.** Typed relations become an edges table next to the search
  index, so "every lesson that is an instance of this failure class" is one query. The same tables export as RDF
  when we want Cognee or Graphiti to read them, so the graph-store option stays open without becoming the record.
- **Organization comes from the model.** A flat folder of 1,318 files is fine for a machine and
  hard for a person browsing in Obsidian. Typed kinds and domains generate views (per domain, per failure class,
  superseded or current) while the files stay where they are. Links use names, so nothing breaks.

The cost is a schema, a validator and a migration of the existing frontmatter, done by script, with relations added
as the dream wake reads files. As built (2026-12-01), the memory write hook (`allow_memory_writes`) validates every lesson write through one shared validation function, and `ws` is the one command that writes lessons. A schema would extend that function.

## Memory and the ontology path share one pattern

The ontology assessment from earlier today reaches the same architecture for a different kind of knowledge: plain
files in git are the record, a typed schema says what fields mean, and everything else is generated and checked.

- **One schema language for both.** The typed memory model above is a small ontology. A LinkML schema declares its
  kinds, fields and relations, with the function and domain lists as enums. The memory write
  hook, once it validates, checks against it. This is step 5 of the ontology build plan, the workspace frontmatter, applied to memory
  first.
- **Lessons move from memory into domain context files.** Memory holds experience (what happened, with its Why), and domain context
  files and ontologies hold knowledge (what is true). A lesson that proves to hold moves from memory into a domain
  context file. When the knowledge is structured, such as billing terms, it becomes ontology terms and rules.
- **Cognee's grounding belongs to the ontology side.** When we turn documents such as contracts into a graph, a
  generated OWL file can ground the extraction. For agent memory it would add a second store.
- **The index serves both.** The same SQLite pattern can index domain context files and ontology terms, so `recall`
  can search memory and knowledge together while each keeps its own source files.

## Four findings would change this recommendation

- **Semantic search adds nothing on the replay set.** Then the index stays keyword-only, which costs no model.
- **The corpus grows tenfold,** to about 13,000 files. Full-text search still holds there, but the briefing search
  and the rerank would need measuring again.
- **Several people or machines need to share one memory.** Then a server store earns its operating cost, and
  Graphiti's model is the first to evaluate.
- **We need questions over time,** such as "what did I believe about X in August". Then Graphiti's validity windows
  or a temporal table become worth building.

## Sources

- [StateMemBench, "Can Agent Memory Systems Track Evolving State?"](https://arxiv.org/abs/2608.19652)
- [MemoryArena](https://arxiv.org/abs/2602.16313)
- [Letta, benchmarking agent memory](https://www.letta.com/blog/benchmarking-ai-agent-memory)
- [Mem0, AI memory benchmarks](https://mem0.ai/blog/ai-memory-benchmarks)
- [Zep paper](https://arxiv.org/abs/2501.13956)
- [Graphiti on the Thoughtworks Radar](https://www.thoughtworks.com/radar/platforms/graphiti)
- [Cognee ontology grounding](https://docs.cognee.ai/core-concepts/further-concepts/ontologies)
- [basic-memory changelog](https://raw.githubusercontent.com/basicmachines-co/basic-memory/main/CHANGELOG.md)
- [Claude Code memory](https://code.claude.com/docs/en/memory)
- [Anthropic, context management and the memory tool](https://www.anthropic.com/news/context-management)
- [Cline, why it does not index your codebase](https://cline.bot/blog/why-cline-doesnt-index-your-codebase-and-why-thats-a-good-thing)
- [Cursor semantic search](https://cursor.com/docs/context/semantic-search)
- [Kuzu archived, The Register](https://www.theregister.com/2025/10/14/kuzudb_abandoned/)

### Unverified facts

- Most external figures rest on one source each, and benchmark figures are vendor-run unless stated.
- Current versions and licences of Cognee, Letta and Graphiti.
- A-Mem, MemoryOS, Memobase and OpenAI memory were not researched.
- The Claude Code creator's remarks on dropping embeddings come from a secondary write-up.
