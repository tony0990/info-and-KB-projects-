# Normalization Review — Museum Provenance Database

This review is based on the 17 relations and constraints in `01_schema.sql` and the reconciled relational model in `03_logical_model.md`.

## First Normal Form (1NF)

**Requirement:** Every row has a key, and each column stores one atomic value rather than a list or repeating group.

**Assessment: Satisfied.** Each table has a declared primary key. The schema stores one source, owner, event, location, or date bound per column. Multiple pieces of evidence, exhibition links, and conservator assignments are represented as separate rows in bridge tables rather than as lists inside a field. Amount and currency are separate columns. Long text fields such as `notes` and `wording` still hold a single text value per row, so their length does not violate 1NF.

## Second Normal Form (2NF)

**Requirement:** The table is in 1NF, and every non-key attribute depends on the whole candidate key, not just part of a composite key.

**Assessment: Satisfied.** Most relations have a single-column primary key, so partial dependency on part of the primary key cannot occur. The three relations with composite keys are:

| Relation | Composite primary key | Non-key attributes and dependency |
|---|---|---|
| `PERIOD_EVIDENCE` | `(period_id, claim_id)` | `stance` describes how this specific claim supports or contradicts this specific period; it depends on the pair. |
| `LOAN_EXHIBITION` | `(loan_event_id, exhibition_id)` | No non-key attributes. |
| `RESTORATION_CONSERVATOR` | `(event_id, conservator_id)` | `role` describes the conservator's role in that specific restoration; it depends on the pair. |

No attribute in these relations depends on only one component of its composite key.

## Third Normal Form (3NF)

**Requirement:** The table is in 2NF, and non-key attributes depend on the key, the whole key, and nothing but the key. Non-key attributes should not determine other non-key attributes.

**Assessment: Satisfied by the intended design.** Entity details are kept in their own relations and referenced by keys. For example, party names and types are stored in `PARTY`, source details in `SOURCE`, and location details in `LOCATION`; claims, events, objects, and ownership periods store references to those entities instead of copying their descriptive data. Subtype tables (`PERSON`, `INSTITUTION`, `CONSERVATOR`, `ACQUISITION`, `LOAN`, and `RESTORATION`) keep subtype-specific information separate from their parent relation. Many-to-many relationships are represented by bridge tables.

## Redundancy and integrity notes

- `PERSON.party_type`, `INSTITUTION.party_type`, and the event `event_type` values in subtype relations repeat type information already represented by the parent/type of the relation. The SQL uses composite foreign keys and checks to keep those values consistent. This is controlled redundancy used to enforce subtype correctness; it should be explained in the report rather than presented as a failure of 3NF.
- A party can have more than one subtype row (for example, a person who is also a conservator). The model treats `CONSERVATOR` as a role, not as a mutually exclusive party category.
- `OWNERSHIP_PERIOD` records date ranges for historical ownership. Its optional acquisition-event references are constrained to acquisitions for the same object, and the SQL checks date order and ongoing-period rules.
- `MUSEUM_OBJECT.accession_no` is nullable because an object may not yet have an accession number. A filtered unique index prevents duplicate non-null accession numbers.

## Conclusion

The 17-table design satisfies 1NF, 2NF, and 3NF under its intended functional dependencies. The SQL adds domain checks, date-range checks, composite foreign keys, and filtered uniqueness rules to protect data quality. These are integrity constraints; they do not add relations or change the normalization conclusion.

---

## M5-02 — Raw form 1: Curator's provenance card

The example below follows the project's provenance-card example. One card describes one object and contains several provenance entries. Each entry records a claimed owner, a period, and a source. The values demonstrate the normalization process; they are project example data, not a claim that these historical events have been independently verified.

### UNF — Unnormalized form

One paper card per object, with a repeating `provenance_entries` group. Each entry is written as:

`(owner; owner_type; city; country; period; source; author; source_year; confidence)`

| Object no. | Title | Repeating provenance entries |
|---|---|---|
| OBJ-001 | Bronze vase | (Weber family; FAMILY; Vienna; Austria; until c.1920; Weber inventory; H. Weber; 1919; CERTAIN); (L. Kaufmann; PERSON; Berlin; Germany; 1920–1935; Lepke sale catalogue; R. Lepke; 1935; PROBABLE); (L. Kaufmann; PERSON; Berlin; Germany; 1920–1937; Kaufmann letter; L. Kaufmann; 1946; POSSIBLE) |
| OBJ-002 | Ivory panel | (L. Kaufmann; PERSON; Berlin; Germany; probably 1925–1938; Kaufmann letter; L. Kaufmann; 1946; PROBABLE) |

**Problem removed next:** entries are a repeating group inside a cell, and the period strings combine uncertain start/end information in one text value.

### 1NF — One atomic provenance entry per row

Split the repeating group into rows and represent uncertain periods with numeric bounds. Use a *provisional* key `(object_no, owner, source)` for this card example.

| Object no. | Title | Owner | Owner type | City | Country | Source | Author | Source year | Start from | Start to | End from | End to | Confidence |
|---|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---|
| OBJ-001 | Bronze vase | Weber family | FAMILY | Vienna | Austria | Weber inventory | H. Weber | 1919 | NULL | NULL | 1915 | 1925 | CERTAIN |
| OBJ-001 | Bronze vase | L. Kaufmann | PERSON | Berlin | Germany | Lepke sale catalogue | R. Lepke | 1935 | 1920 | 1920 | 1935 | 1935 | PROBABLE |
| OBJ-001 | Bronze vase | L. Kaufmann | PERSON | Berlin | Germany | Kaufmann letter | L. Kaufmann | 1946 | 1920 | 1920 | 1937 | 1937 | POSSIBLE |
| OBJ-002 | Ivory panel | L. Kaufmann | PERSON | Berlin | Germany | Kaufmann letter | L. Kaufmann | 1946 | 1925 | 1925 | 1938 | 1938 | PROBABLE |

The uncertain `until c.1920` example is retained as the date range `1915–1925` used in the project's sample table. All other period bounds above are transcribed from that example.

**Problem removed next:** the composite key has partial dependencies. The object number determines the title; the source determines its author and year; and the owner determines the owner type and city in this sample. Those values repeat across claims.

### 2NF — Remove partial dependencies

Under the sample's provisional dependencies, separate attributes that depend on only part of `(object_no, owner, source)`:

- `OBJECT_SAMPLE(object_no PK, title)` — `object_no → title`
- `OWNER_SAMPLE(owner PK, owner_type, city, country)` — `owner → owner_type, city, country`
- `SOURCE_SAMPLE(source PK, author, source_year)` — `source → author, source_year`
- `CLAIM_SAMPLE(object_no FK, owner FK, source FK, start_from, start_to, end_from, end_to, confidence)` — `(object_no, owner, source) → date bounds, confidence`

The three descriptive relations each have a single-column key. In `CLAIM_SAMPLE`, the whole provisional composite key determines the claim's dates and confidence.

**Sample rows after decomposition** (the tables below show all four claim rows plus the distinct object, owner, and source rows represented by them):

`OBJECT_SAMPLE`

| object_no (PK) | title |
|---|---|
| OBJ-001 | Bronze vase |
| OBJ-002 | Ivory panel |

`OWNER_SAMPLE`

| owner (PK) | owner_type | city | country |
|---|---|---|---|
| Weber family | FAMILY | Vienna | Austria |
| L. Kaufmann | PERSON | Berlin | Germany |

`SOURCE_SAMPLE`

| source (PK) | author | source_year |
|---|---|---:|
| Weber inventory | H. Weber | 1919 |
| Lepke sale catalogue | R. Lepke | 1935 |
| Kaufmann letter | L. Kaufmann | 1946 |

`CLAIM_SAMPLE`

| object_no (FK) | owner (FK) | source (FK) | Period bounds (start_from, start_to, end_from, end_to) | confidence |
|---|---|---|---|---|
| OBJ-001 | Weber family | Weber inventory | (NULL, NULL, 1915, 1925) | CERTAIN |
| OBJ-001 | L. Kaufmann | Lepke sale catalogue | (1920, 1920, 1935, 1935) | PROBABLE |
| OBJ-001 | L. Kaufmann | Kaufmann letter | (1920, 1920, 1937, 1937) | POSSIBLE |
| OBJ-002 | L. Kaufmann | Kaufmann letter | (1925, 1925, 1938, 1938) | PROBABLE |

**Problem removed next:** `OWNER_SAMPLE` still contains a transitive dependency: `owner → city → country`. City and country are location facts and should not be copied into every owner row. Also, owner names and source titles are not reliable unique identifiers, and one object/owner/source combination may have multiple claims.

### 3NF — Remove transitive dependencies and use stable keys

Replace descriptive text as identifiers with surrogate keys, represent the location hierarchy once, and give each claim its own `claim_id` so multiple claims from the same source about the same owner and object can coexist.

- `MUSEUM_OBJECT(object_id PK, accession_no, title, ...)`
- `PARTY(party_id PK, name, party_type)`
- `LOCATION(location_id PK, name, location_type, parent_location_id FK → LOCATION.location_id)`
- `SOURCE(source_id PK, title, source_type, author, pub_year, reference, reliability)`
- `CLAIM(claim_id PK, source_id FK → SOURCE.source_id, object_id FK → MUSEUM_OBJECT.object_id, claim_type, owner_party_id FK → PARTY.party_id, event_id, start_from, start_to, end_from, end_to, confidence, wording, page_ref)`

`city → country` is represented through `LOCATION.parent_location_id`: the city row points to the country row. Each claim references its object, source, and (when it is an ownership claim) owner. Dates and confidence belong to that individual claim. This maps the raw form to the project's logical model and avoids repeating object, party, source, and location descriptions.

**Sample rows in the 3NF relations** (IDs below are illustrative surrogate keys; descriptive values and claim facts are from the project's example card):

`MUSEUM_OBJECT`

| object_id (PK) | accession_no | title |
|---:|---|---|
| 1001 | OBJ-001 | Bronze vase |
| 1002 | OBJ-002 | Ivory panel |

`PARTY`

| party_id (PK) | name | party_type |
|---:|---|---|
| 501 | Weber family | FAMILY |
| 502 | L. Kaufmann | PERSON |

`LOCATION`

| location_id (PK) | name | location_type | parent_location_id (FK) |
|---:|---|---|---:|
| 201 | Austria | COUNTRY | NULL |
| 202 | Vienna | CITY | 201 |
| 203 | Germany | COUNTRY | NULL |
| 204 | Berlin | CITY | 203 |

`SOURCE`

| source_id (PK) | title | author | pub_year |
|---:|---|---|---:|
| 901 | Weber inventory | H. Weber | 1919 |
| 902 | Lepke sale catalogue | R. Lepke | 1935 |
| 903 | Kaufmann letter | L. Kaufmann | 1946 |

`CLAIM` — four rows, including two separate claims from the same source about the same owner/object; that is why the final model uses `claim_id`.

| claim_id (PK) | source_id (FK) | object_id (FK) | owner_party_id (FK) | Start from/to | End from/to | confidence |
|---:|---:|---:|---:|---|---|---|
| 1 | 901 | 1001 | 501 | NULL / NULL | 1915 / 1925 | CERTAIN |
| 2 | 902 | 1001 | 502 | 1920 / 1920 | 1935 / 1935 | PROBABLE |
| 3 | 903 | 1001 | 502 | 1920 / 1920 | 1937 / 1937 | POSSIBLE |
| 4 | 903 | 1002 | 502 | 1925 / 1925 | 1938 / 1938 | PROBABLE |

**Functional dependencies used in this example**

| Dependency | Meaning / use |
|---|---|
| `object_no → title` | One object number identifies the object's title in the sample card. |
| `owner → owner_type, city` | Assumed for the sample form only; the production model uses `party_id`, not a person's name, as the identifier. |
| `city → country` | A city is associated with its country; this is the transitive dependency removed at 3NF. |
| `source → author, source_year` | A source's descriptive metadata belongs to `SOURCE`. |
| `(object_no, owner, source) → date bounds, confidence` | Provisional dependency for the shown rows; it is not a safe permanent key because the same source may make more than one claim. The final model assigns a separate `claim_id`. |

### 3NF check for this example

| Normal form | Check | Result |
|---|---|---|
| 1NF | Each claim is a separate row; dates use separate atomic bounds; no repeated list remains in a cell. | Satisfied |
| 2NF | Partial object, owner, and source details are separated from the composite claim key. | Satisfied |
| 3NF | Location, object, party, and source descriptions are stored once in their own relations; claims refer to them by keys. | Satisfied |

---

## M5-03 — Raw form 2: Exhibition loan sheet

This example follows the project's exhibition sheet: one sheet per exhibition, with venue, dates, and a list of loaned objects. The sample values below are the project's example data.

### UNF — Unnormalized form

| Exhibition | Venue | Venue city | Dates | Repeating list of loaned objects `(object_no; title; lender; lender_type; insurance)` |
|---|---|---|---|---|
| Bronze Age Europe | Neues Museum | Berlin | 2018-03-01 to 2018-06-30 | (OBJ-001; Bronze vase; Our museum; INSTITUTION; 200000); (OBJ-007; Bronze helmet; Weber heirs; FAMILY; 80000) |
| Bronze Age Europe (tour) | British Museum | London | 2018-08-01 to 2018-11-30 | (OBJ-001; Bronze vase; Our museum; INSTITUTION; 200000) |

**Problem removed next:** the list of objects is a repeating group in one cell. We cannot reliably search, join, or constrain each loaned object while it is embedded in that list.

### 1NF — One exhibition/object pairing per row

Split each listed object into its own row. The temporary composite key is `(exhibition, object_no)`.

| Exhibition | Venue | Venue city | Start date | End date | Object no. | Title | Lender | Lender type | Insurance |
|---|---|---|---|---|---|---|---|---|---:|
| Bronze Age Europe | Neues Museum | Berlin | 2018-03-01 | 2018-06-30 | OBJ-001 | Bronze vase | Our museum | INSTITUTION | 200000 |
| Bronze Age Europe | Neues Museum | Berlin | 2018-03-01 | 2018-06-30 | OBJ-007 | Bronze helmet | Weber heirs | FAMILY | 80000 |
| Bronze Age Europe (tour) | British Museum | London | 2018-08-01 | 2018-11-30 | OBJ-001 | Bronze vase | Our museum | INSTITUTION | 200000 |

**Functional dependencies identified**

- `exhibition → venue, start_date, end_date`
- `venue → venue_city`
- `object_no → title`
- `lender → lender_type` (sample-form assumption; the final model uses `party_id`)
- `(exhibition, object_no) → lender, insurance` (temporary assumption: one loan for an object in a particular exhibition)

**Problem removed next:** the composite key has partial dependencies: exhibition determines venue and dates; object number determines title. These details repeat on every row for the exhibition/object pair.

### 2NF — Remove partial dependencies

Separate the facts that depend only on one part of the temporary composite key:

- `EXHIBITION_SAMPLE(exhibition PK, venue, venue_city, start_date, end_date)`
- `OBJECT_SAMPLE(object_no PK, title)`
- `EXHIBIT_ITEM_SAMPLE(exhibition FK, object_no FK, lender, lender_type, insurance)` with composite PK `(exhibition, object_no)`

`EXHIBITION_SAMPLE`

| Exhibition (PK) | Venue | Venue city | Start date | End date |
|---|---|---|---|---|
| Bronze Age Europe | Neues Museum | Berlin | 2018-03-01 | 2018-06-30 |
| Bronze Age Europe (tour) | British Museum | London | 2018-08-01 | 2018-11-30 |

`OBJECT_SAMPLE`

| Object no. (PK) | Title |
|---|---|
| OBJ-001 | Bronze vase |
| OBJ-007 | Bronze helmet |

`EXHIBIT_ITEM_SAMPLE`

| Exhibition (PK, FK) | Object no. (PK, FK) | Lender | Lender type | Insurance |
|---|---|---|---|---:|
| Bronze Age Europe | OBJ-001 | Our museum | INSTITUTION | 200000 |
| Bronze Age Europe | OBJ-007 | Weber heirs | FAMILY | 80000 |
| Bronze Age Europe (tour) | OBJ-001 | Our museum | INSTITUTION | 200000 |

**Problem removed next:** `venue → venue_city` and `lender → lender_type` are transitive dependencies in the descriptive relations. More importantly, insurance belongs to the loan itself: the same Bronze vase loan is reused across two touring exhibitions, so storing insurance on each exhibition/object row duplicates a loan fact.

### 3NF — Separate venue, lender, and loan/exhibition relationship

Move location facts to `LOCATION` and lender identity/type to `PARTY`. Represent the loan as its own event/subtype, then connect loans to exhibitions through a bridge relation. This reveals the **many-to-many (M:N)** relationship:

- One loan can be associated with multiple exhibitions during a tour.
- One exhibition can contain multiple loans.
- Therefore, `LOAN` and `EXHIBITION` require the bridge table `LOAN_EXHIBITION`.

The final logical relations in this project's SQL are:

- `EVENT(event_id PK, object_id FK, event_type, year_from, year_to, location_id FK, notes)`
- `LOAN(event_id PK/FK → EVENT.event_id, event_type, lender_id FK → PARTY.party_id, borrower_id FK → INSTITUTION.party_id, insurance_value)`
- `EXHIBITION(exhibition_id PK, title, start_date, end_date, venue_location_id FK → LOCATION.location_id, organiser_id FK → INSTITUTION.party_id)`
- `LOAN_EXHIBITION(loan_event_id PK/FK → LOAN.event_id, exhibition_id PK/FK → EXHIBITION.exhibition_id)`
- `MUSEUM_OBJECT(object_id PK, accession_no, title, ...)`, `PARTY(party_id PK, name, party_type)`, and `LOCATION(location_id PK, name, location_type, parent_location_id FK → LOCATION.location_id)` store object, lender, and venue details once.

**Illustrative final rows** (IDs are sample identifiers; object, title, venue, dates, lender, and insurance follow the project example):

`LOAN` (with its related event identifying the object)

| event_id / loan_event_id (PK) | Object | Lender | Insurance value |
|---:|---|---|---:|
| 7001 | OBJ-001 — Bronze vase | Our museum | 200000 |
| 7002 | OBJ-007 — Bronze helmet | Weber heirs | 80000 |

`EXHIBITION`

| exhibition_id (PK) | Title | Venue | Start date | End date |
|---:|---|---|---|---|
| 801 | Bronze Age Europe | Neues Museum, Berlin | 2018-03-01 | 2018-06-30 |
| 802 | Bronze Age Europe (tour) | British Museum, London | 2018-08-01 | 2018-11-30 |

`LOAN_EXHIBITION` (composite PK: `(loan_event_id, exhibition_id)`)

| Loan event ID (PK, FK) | Exhibition ID (PK, FK) |
|---:|---:|
| 7001 | 801 |
| 7002 | 801 |
| 7001 | 802 |

The first loan is linked to both exhibitions, and the first exhibition contains two loans. That row pattern demonstrates M:N directly.

### 3NF check for this example

| Normal form | Check | Result |
|---|---|---|
| 1NF | Each loaned object is one row; no embedded list remains. | Satisfied |
| 2NF | Exhibition-level details and object-level titles are separated from the composite exhibition/object key. | Satisfied |
| 3NF | Venue and lender descriptions are stored in their entity relations; insurance is stored with the loan; M:N is represented by `LOAN_EXHIBITION`. | Satisfied |
