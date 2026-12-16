# Member 5 — Logical Relational Model

This document records the logical relations implemented by `01_schema.sql`. Primary keys are **underlined** and foreign keys are *italicized* with their referenced relation. Attribute types, nullability, and check constraints are defined in the SQL file.

## Relations

1. `LOCATION`(<u>location_id</u>, name, location_type, *parent_location_id* → `LOCATION.location_id`)
2. `PARTY`(<u>party_id</u>, name, party_type)
3. `PERSON`(<u><em>party_id</em></u>, <em>party_type</em>, birth_year, death_year; composite FK `(party_id, party_type)` → `PARTY(party_id, party_type)`)
4. `INSTITUTION`(<u><em>party_id</em></u>, <em>party_type</em>, institution_type, *location_id* → `LOCATION.location_id`; composite FK `(party_id, party_type)` → `PARTY(party_id, party_type)`)
5. `CONSERVATOR`(<u><em>party_id</em></u> → `PARTY.party_id`, specialty)
6. `MUSEUM_OBJECT`(<u>object_id</u>, accession_no, title, object_type, *parent_object_id* → `MUSEUM_OBJECT.object_id`, *holder_id* → `INSTITUTION.party_id`, *current_location_id* → `LOCATION.location_id`)
7. `SOURCE`(<u>source_id</u>, title, source_type, author, pub_year, reference, reliability)
8. `EVENT`(<u>event_id</u>, *object_id* → `MUSEUM_OBJECT.object_id`, event_type, year_from, year_to, *location_id* → `LOCATION.location_id`, notes)
9. `ACQUISITION`(<u><em>event_id</em></u>, <em>event_type</em>, <em>object_id</em>, method, *to_party_id* → `PARTY.party_id`, *from_party_id* → `PARTY.party_id`, price_amount, currency; composite FKs `(event_id, event_type)` → `EVENT(event_id, event_type)` and `(event_id, object_id)` → `EVENT(event_id, object_id)`)
10. `LOAN`(<u><em>event_id</em></u>, <em>event_type</em>, *lender_id* → `PARTY.party_id`, *borrower_id* → `INSTITUTION.party_id`, insurance_value; composite FK `(event_id, event_type)` → `EVENT(event_id, event_type)`)
11. `RESTORATION`(<u><em>event_id</em></u>, <em>event_type</em>, treatment, condition_before, condition_after; composite FK `(event_id, event_type)` → `EVENT(event_id, event_type)`)
12. `EXHIBITION`(<u>exhibition_id</u>, title, start_date, end_date, *venue_location_id* → `LOCATION.location_id`, *organiser_id* → `INSTITUTION.party_id`)
13. `CLAIM`(<u>claim_id</u>, *source_id* → `SOURCE.source_id`, *object_id* → `MUSEUM_OBJECT.object_id`, claim_type, *owner_party_id* → `PARTY.party_id`, *event_id, object_id* → `EVENT(event_id, object_id)`, start_from, start_to, end_from, end_to, confidence, wording, page_ref)
14. `OWNERSHIP_PERIOD`(<u>period_id</u>, *object_id* → `MUSEUM_OBJECT.object_id`, *owner_id* → `PARTY.party_id`, start_from, start_to, end_from, end_to, is_ongoing, certainty, *start_event_id*, *end_event_id*; composite FKs `(start_event_id, object_id)` and `(end_event_id, object_id)` → `ACQUISITION(event_id, object_id)`)
15. `PERIOD_EVIDENCE`(<u><em>period_id</em></u> → `OWNERSHIP_PERIOD.period_id`, <u><em>claim_id</em></u> → `CLAIM.claim_id`, stance)
16. `LOAN_EXHIBITION`(<u><em>loan_event_id</em></u> → `LOAN.event_id`, <u><em>exhibition_id</em></u> → `EXHIBITION.exhibition_id`)
17. `RESTORATION_CONSERVATOR`(<u><em>event_id</em></u> → `RESTORATION.event_id`, <u><em>conservator_id</em></u> → `CONSERVATOR.party_id`, role)

## Relationships captured

- A location can contain child locations; the parent link is recursive and optional.
- A party can have a person, institution, and/or conservator subtype row. `PERSON` and `INSTITUTION` use the same `party_id` as their parent key. The database stores `party_type` in those subtype tables as well and uses a composite FK to keep the subtype consistent with `PARTY`.
- A museum object can have a parent object, a holding institution, and a current location. Accession numbers are optional, but when supplied they must be unique.
- Each event belongs to one object. Acquisition, loan, and restoration are event subtypes that reuse `event_id` as their PK.
- `PERIOD_EVIDENCE`, `LOAN_EXHIBITION`, and `RESTORATION_CONSERVATOR` implement many-to-many relationships with composite primary keys.

## Differences between the source DBML and the SQL implementation

The SQL is the implementation reference for this member's deliverable. It adds integrity details that were not fully expressed in the source DBML:

- `PERSON` and `INSTITUTION` store `party_type`; composite foreign keys enforce that each subtype matches its parent party type.
- `EVENT` has unique key pairs `(event_id, event_type)` and `(event_id, object_id)`. The three event subtype tables repeat `event_type` (and acquisition also repeats `object_id`) so composite foreign keys can prevent linking a subtype to an event of the wrong kind or object.
- For `ACQUISITION`, the SQL declares composite FKs `(event_id, event_type)` → `EVENT(event_id, event_type)` and `(event_id, object_id)` → `EVENT(event_id, object_id)`. For `LOAN` and `RESTORATION`, `(event_id, event_type)` references the matching event type.
- `CLAIM` checks that ownership claims have an owner and event claims have an event, and that the event refers to the same object. Claim types, confidence labels, date ranges, and several other domains are constrained.
- `OWNERSHIP_PERIOD` stores `start_event_id` and `end_event_id`; SQL links each one, together with the period's `object_id`, to the matching acquisition event for that same object. These optional event references are unique when present. It also checks date ordering, ongoing status, and certainty.
- `EXHIBITION` calls the venue and organiser FKs `venue_location_id` and `organiser_id`; these are the SQL column names for the corresponding venue and organising institution.

These are implementation constraints and do not add extra relations to the 17-table conceptual/logical model. The PK/FK markings above follow the SQL keys (including composite relationship keys).
