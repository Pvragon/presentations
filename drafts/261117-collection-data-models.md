---
template: prez-page-source
version: 0.1.0
summary: Source for the prez draft comparing the collection data models of Scryfall, Moxfield, Archidekt, TopDecked and EDHREC, with entity diagrams, for the Augur data-model discussion.
created: 2026-11-17
last_updated: 2026-11-17
maintainer: Rowan (session 261117-augur-build)
---

# How five MTG sites model a card collection

Draft for the Augur data-model discussion, 2026-11-17. Scryfall's model is its bulk card data,
120,019 card objects in the local copy. The other four models are documented in the Augur site
teardowns.

## No site stores a physical card as its own record

| Site | Root unit | One row means |
|---|---|---|
| Scryfall | Card | One printing, one language |
| Moxfield | Entry | Identical copies, one binder |
| Archidekt | Record | One import row |
| TopDecked | Binder | A whole binder |
| EDHREC | None | No collection |

Every collection app stores a quantity on a row and groups copies that look alike. None gives a
copy its own identity, which is why none of them can say which deck a specific copy is in.

## Scryfall's card is a printing, and the oracle id ties printings together

A Scryfall card object is one printing of one card in one language. Every printing of the same
card shares an `oracle_id`, so all Sol Rings group together. Double-faced cards keep each side in
`card_faces`. The `finishes` list says which finishes the printing exists in (`nonfoil`, `foil`,
`etched`); it describes the printing, not a copy anyone owns.

<!-- diagram: scryfall -->
```mermaid
erDiagram
    SET ||--o{ CARD : contains
    ORACLE_ID ||--o{ CARD : "printed as"
    ORACLE_ID ||--o{ RULING : has
    CARD ||--o{ CARD_FACE : "faces of a double-faced card"
    CARD }o--o{ CARD : "all_parts: tokens, combo pieces"
    CARD {
        uuid id "one printing in one language"
        uuid oracle_id "same for every printing"
        string name
        string set "set code, e.g. eoc"
        string collector_number "e.g. 57"
        string lang "en, ja, ph"
        list finishes "nonfoil, foil, etched"
        object prices "usd, usd_foil, usd_etched, eur, tix"
        string layout "normal, transform, split"
    }
    SET {
        uuid id
        string code
        string name
        date released_at
    }
    CARD_FACE {
        string name
        string mana_cost
        string oracle_text
    }
    ORACLE_ID {
        uuid oracle_id "a field on CARD, not a separate object"
    }
    RULING {
        uuid oracle_id
        string comment
    }
```

Scryfall has no collection, owner, condition or location. It is the reference layer every app
below points into.

## Moxfield stores identical copies as one entry in at most one binder

An entry holds a quantity of copies that match on printing, finish, condition, language, alter,
proxy and purchase price. Import merged 109 such groups in Jaime's file. A binder is optional and
holds whole entries. Tags live on deck cards, not on the collection. The API sends a `deckId` on
entries that no screen sets.

<!-- diagram: moxfield -->
```mermaid
erDiagram
    USER ||--|| COLLECTION : owns
    COLLECTION ||--o{ ENTRY : holds
    ENTRY }o--|| PRINTING : "is a copy of"
    ENTRY }o--o| BINDER : "sits in"
    USER ||--o{ DECK : builds
    DECK ||--o{ DECK_CARD : lists
    DECK_CARD }o--|| PRINTING : names
    ENTRY {
        string id "7 characters"
        int quantity
        enum condition "mint to damaged"
        enum finish "nonFoil, foil, etched"
        object language "20 languages"
        enum game "paper, arena, mtgo"
        bool isAlter
        bool isProxy
        number purchasePrice "stored, never shown"
        string notes
        object deck "deckId, never set by any screen"
    }
    BINDER {
        string id
        string name
        enum visibility "public, unlisted, private"
    }
    DECK {
        string id
        string format "wishList is also a deck"
    }
    DECK_CARD {
        int quantity
        list tags "by card name"
    }
    PRINTING {
        string id
        string scryfall_id
    }
```

## Archidekt stores one record per import row, with no location

A record is a quantity of one printing in one state. Identical rows stay separate records (110
duplicate keys after importing Jaime's file). There is no binder or location; labels are the only
way to group. A deck card's ownership is computed when the page loads, as a 0, 1 or 2 code.

<!-- diagram: archidekt -->
```mermaid
erDiagram
    USER ||--o{ COLLECTION : "one per game"
    COLLECTION ||--o{ RECORD : holds
    RECORD }o--|| PRINTING : "is a copy of"
    RECORD }o--o{ LABEL : tagged
    USER ||--o{ DECK : builds
    DECK ||--o{ DECK_CARD : lists
    DECK_CARD }o--|| PRINTING : names
    RECORD {
        int id
        int card "printing id"
        int quantity
        string modifier "Normal, Foil, Etched"
        int condition "1 NM to 5 Damaged"
        int language "1 EN to 11 ES"
        list tags "label ids"
        number purchasePrice
        datetime createdAt
        datetime modifiedAt
    }
    LABEL {
        int id
        string name
        string color
    }
    DECK {
        int id
        bool private
        bool theorycrafted "claims no cards"
    }
    DECK_CARD {
        int quantity
        string modifier
        list categories
        int owned "computed: 0 none, 1 other printing, 2 exact"
    }
    PRINTING {
        int id
        uuid uid "Scryfall id"
    }
```

## TopDecked stores each binder as one document, keyed by oracle id then printing

A binder is a single document holding the whole binder: a map from oracle id to Scryfall printing
id to a list of entries. A tracked deck is a separate document that holds its own copies, so
tracking a deck adds copies to the count instead of reserving ones already owned.

<!-- diagram: topdecked -->
```mermaid
erDiagram
    USER ||--o{ BINDER : owns
    BINDER ||--o{ ORACLE_KEY : "cards map, level 1"
    ORACLE_KEY ||--o{ PRINTING_KEY : "level 2"
    PRINTING_KEY ||--o{ ENTRY : "list of entries"
    USER ||--o{ DECK : builds
    DECK ||--o{ DECK_CARD : "main, sb, maybe, command"
    BINDER {
        uuid id
        enum type "haves, wants, trades, custom"
        bool inventoryEnabled "counts as owned"
        int version "bumped per save"
    }
    ORACLE_KEY {
        uuid oracle_id
    }
    PRINTING_KEY {
        uuid scryfall_id
    }
    ENTRY {
        uuid refId
        int quantity
        string finish "or counts per finish when copies differ"
        string condition "or counts per condition"
        string language "free text"
        list tags
        number priceAcquired
        number priceSale
        string signing "incl. Sent, Received"
        string alteration
        string notes
    }
    DECK {
        uuid id
        bool tracked "holds its own copies"
    }
    DECK_CARD {
        uuid id "Scryfall id"
        int quantity
        string finish
    }
```

## EDHREC models card statistics in a context, and nothing owned

EDHREC has no collection or owned card. Its data is a card seen in a context: how many decks for a
commander run it, and how much more often than average. Recs takes a deck list and returns cards to
add and cut, each with an oracle id and a score.

<!-- diagram: edhrec -->
```mermaid
erDiagram
    COMMANDER_PAGE ||--o{ CARD_LIST : "12 lists"
    CARD_LIST ||--o{ CARD_VIEW : shows
    RECS_REQUEST ||--|| RECS_RESPONSE : returns
    RECS_RESPONSE ||--o{ REC : "inRecs, outRecs"
    CARD_VIEW {
        uuid id "Scryfall id"
        string name
        int num_decks
        int potential_decks
        float synergy
        float lift
        float trend_zscore
    }
    REC {
        uuid oracle_id
        string name
        string primary_type
        float score
    }
    RECS_REQUEST {
        list cards "deck list lines"
        list commanders
    }
    COMMANDER_PAGE {
        int num_decks
        object tag_counts
        object bracket_counts
    }
```

## Augur hangs each physical card directly off Scryfall's default card

Scryfall's default bulk file holds exactly one record per set and collector number: 120,019
records and 120,019 distinct pairs. Each record is the English printing, or the only language a
card was printed in, and it carries the prices and the TCGplayer product id. That file is the
printing table as Scryfall ships it. A different card face has its own collector number, so it is
a different card.

A physical card is one actual card. It takes the four dimensions of a TCGplayer SKU (product,
language, printing, condition) and adds what only an individual card has: its own id, where it
sits, what was paid, its flags and notes. Each physical card maps to exactly one TCGplayer SKU, so
"Near Mint Japanese foils" is a grouping and needs no table.

## Augur, Deckwright and Vizier share one catalog keyed by oracle id

Three products sit on the same card data from day one. Vizier is the chatbot, Deckwright builds
decks, and Augur manages the collection. The catalog has two Scryfall levels: the oracle card (what
a card does, one per `oracle_id`) and the printing (one per set and collector number). Deckwright's
knowledge about what a card does hangs off the oracle card, so every printing inherits it. Augur's
physical cards hang off the printing. A deck lists oracle cards; a claim ties a physical card to
the deck that holds it.

<!-- diagram: unified-model -->
```mermaid
erDiagram
    ORACLE_CARD ||--o{ SCRYFALL_CARD : "printed as"
    ORACLE_CARD ||--o| DW_ROLE : "roles and effects"
    ORACLE_CARD ||--o{ DW_TAGGING : tagged
    DW_TAG ||--o{ DW_TAGGING : applies
    ORACLE_CARD ||--o| DW_SIGNAL : "play and market signals"
    SCRYFALL_CARD ||--o{ PHYSICAL_CARD : "copies of"
    SCRYFALL_CARD ||--o{ PRICE_CHANGE : "priced over time"
    CARD_ALIAS }o--|| SCRYFALL_CARD : "retired printing maps to"
    LOCATION ||--o{ PHYSICAL_CARD : holds
    LOCATION ||--o{ LOCATION : contains
    DECK ||--o{ DECK_VERSION : "saved as"
    DECK_VERSION ||--o{ DECK_CARD : lists
    ORACLE_CARD ||--o{ DECK_CARD : "is listed as"
    DECK ||--o{ CLAIM : holds
    PHYSICAL_CARD ||--o| CLAIM : "claimed by"
    ORACLE_CARD {
        uuid oracle_id "Scryfall oracle_cards file"
        string name
        string type_line
        string oracle_text
        string color_identity
        string legal_commander
    }
    SCRYFALL_CARD {
        uuid id "default record, one per set and number"
        uuid oracle_id
        string set
        string collector_number "text, e.g. 256ap"
        string lang "en, or the only language printed"
        list finishes "nonfoil, foil, etched"
        int tcgplayer_id
        int tcgplayer_etched_id
    }
    DW_ROLE {
        uuid oracle_id "roles.sqlite"
        string roles
        string effects
        float coverage
    }
    DW_TAGGING {
        uuid oracle_id "cards.sqlite taggings"
        string tag_id
        string weight
    }
    DW_TAG {
        string tag_id
        string label
    }
    DW_SIGNAL {
        uuid oracle_id "signals.sqlite"
        float play_rate
        float cedh_rate
        float cube_elo
    }
    PHYSICAL_CARD {
        uuid id
        uuid scryfall_id "SKU: product"
        string language "SKU: language"
        enum finish "SKU: printing, one of the card's finishes"
        enum condition "SKU: condition"
        bool signed
        bool altered
        bool proxy
        date acquired_on
        number paid
        uuid location_id
        string notes
        int version "bumped per change"
    }
    PRICE_CHANGE {
        uuid scryfall_id
        enum finish
        string market "tcgplayer, cardmarket, cardhoarder"
        string currency "usd, eur, tix"
        date valid_from "Scryfall's updated_at"
        number price "null means no listing"
    }
    CARD_ALIAS {
        string set
        string collector_number
        uuid scryfall_id
        string reason
    }
    LOCATION {
        uuid id
        string name "box, binder, deck box"
        enum kind "includes away: lent, grader"
    }
    DECK {
        string deck_id "the physical deck, e.g. leinore"
        string commander_oracle_id
        bool built "a built deck can claim cards"
    }
    DECK_VERSION {
        string deck_id
        int number "v1, v2"
        datetime saved_at
        string kind "tune, build"
    }
    DECK_CARD {
        string deck_id
        int version
        uuid oracle_id "today Deckwright keys by name"
        int quantity
        uuid preferred_scryfall_id "optional printing"
    }
    CLAIM {
        string deck_id
        uuid physical_card_id
        uuid oracle_id "which deck card it fills"
    }
```

Prefixes show who owns what. Scryfall's two tables are loaded unedited. `DW_` tables and the deck
tables are Deckwright's. Physical cards, locations, claims, price changes and aliases are Augur's.

- **A price row records a change.** It means "from this day the price was X"; the price on any day
  is the latest row on or before it. Each daily Scryfall file holds 357,876 prices, so copying all
  of them daily would add about 130 million rows a year. The date is Scryfall's `updated_at` for
  the file, and a null price means no listing, never zero. History starts the day the job does,
  because Scryfall keeps no past prices.
- **A claim belongs to the deck, not a version.** Versions are plans. The built deck claims
  physical cards, and each claim names the deck card it fills.
- **Deckwright's deck files key cards by name today.** `cards.json` in each deck version is keyed
  by card name, so the join to the catalog needs `oracle_id` on every deck card, plus an optional
  preferred printing. Names break on double-faced and split cards.

<!-- diagram: three-products -->
```mermaid
flowchart LR
    SF["Scryfall daily bulk files"] --> CAT["Shared catalog: oracle cards, printings, price changes"]
    DW["Deckwright: roles, tags, signals, decks"] --> CAT
    AU["Augur: physical cards, locations, claims"] --> CAT
    VZ["Vizier: the chatbot"] --> SVC["One service: queries and change sets"]
    SVC --> DW
    SVC --> AU
```

Vizier owns no catalog data in this design. It reads and proposes changes through the same service
the screens use: Augur's queries and change sets, and Deckwright's deck operations. Whether Vizier
keeps data of its own, such as conversations or preferences, is open.
