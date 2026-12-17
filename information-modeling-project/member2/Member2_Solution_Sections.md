---
title: "Museum Provenance: Member 2 solution sections"
subtitle: "Objects, fragments, locations, loans and exhibitions"
---

# 1. Scope and three key distinctions

This part covers OBJECT (with fragments), LOCATION, LOAN, EXHIBITION, queries Q2, Q2b and Q7, and their awkward cases.

- **Owner** is who legally owns an object during an ownership period.
- **Holder** is the institution that physically keeps it now.
- **Location** is the place where it is now.

A loan changes who has the object for a while. It does not change the owner.

# 2. Entity definitions

| Entity | What makes something an instance | What makes one different from another | Attributes |
|---|---|---|---|
| OBJECT | A physical item the museum tracks: a whole object, or a fragment of one, wherever it is now. | object_id (the accession number when one exists; unique but optional). | title, object_type, accession_no |
| LOCATION | A named place at any level — country, city, site, room — that may lie within a larger place. | location_id. | name, location_type |
| LOAN (subtype of EVENT) | An event in which an object was lent for a time without changing its owner. | event_id, shared with EVENT. | insurance_value |
| EXHIBITION | A public show at one venue during a set period. | exhibition_id. | title, start_date, end_date |
| LOAN_EXHIBITION (associative) | One loan shown at one exhibition (from M:N #17). | (loan_event_id, exhibition_id) | — |

# 3. Relationships in two sentences

| # | Relationship | Sentence 1 | Sentence 2 |
|---|---|---|---|
| 8 | OBJECT is part of OBJECT | Each object may be part of exactly one parent object. | Each object may have one or more parts. |
| 9 | INSTITUTION holds OBJECT | Each object may be held by exactly one institution (may: whereabouts can be unknown). | Each institution may hold one or more objects. |
| 10 | OBJECT is kept at LOCATION | Each object may be kept at exactly one location. | Each location may hold one or more objects. |
| 11 | LOCATION lies within LOCATION | Each location may lie within exactly one parent location. | Each location may contain one or more locations. |
| 16a | LOAN is lent by PARTY | Each loan must have exactly one lender party. | Each party may lend in one or more loans. |
| 16b | LOAN is borrowed by INSTITUTION | Each loan must have exactly one borrower institution. | Each institution may borrow in one or more loans. |
| 17 | LOAN is shown at EXHIBITION | Each loan may be shown at one or more exhibitions. | Each exhibition may show objects from one or more loans. |
| 19 | EXHIBITION is held at LOCATION | Each exhibition must be held at exactly one venue. | Each location may host one or more exhibitions. |
| 21 | INSTITUTION is based at LOCATION | Each institution may be based at exactly one location. | Each location may be the base of one or more institutions. |
| 22 | INSTITUTION organises EXHIBITION | Each exhibition may be organised by exactly one institution. | Each institution may organise one or more exhibitions. |

# 4. Diagrams

![Crow's Foot notation](diagrams/er_crowsfoot.png){width=6.5in}

![Chen notation](diagrams/er_chen.png){width=6.5in}

# 5. Design decisions

| Decision | Rejected alternative | Why |
|---|---|---|
| One recursive OBJECT for wholes and fragments | A separate FRAGMENT entity | A fragment needs the same identity, holder, location and history, and can itself have parts. |
| Store only the current holder and location | A custody history entity | The agreed scope is "now". History is a known limit and a likely change request. |
| LOAN to EXHIBITION is many-to-many | exhibition_id on LOAN, or loan_id on EXHIBITION | One loan can tour several venues and one exhibition can show several loans. |
| A loan may have no exhibition | Every loan must be exhibited | Research and conservation loans exist. |
| LOCATION is one hierarchy | city and country columns on other tables | Repeating them creates transitive dependencies and inconsistent names. |
| Lender is a PARTY; borrower is an INSTITUTION | Any party can borrow | A family can lend, but the receiving side is an institution in our scope. |
| Unknown holder or location is NULL | A dummy "unknown" row | A dummy row would be counted by Q2 as another institution. |

# 6. Queries

## Q2: objects whose parts are held by different institutions

![Q2 example](diagrams/statue_parts_q2.png){width=6in}

A recursive CTE starts at root objects, collects parts and parts of parts, and counts the distinct known holders. A root is listed when the count is above 1. The holder of the root itself is not counted, because the question is about the parts.

```sql
-- Q2: root objects whose parts are held by different institutions.
WITH RECURSIVE part_tree AS (
    SELECT root.object_id AS root_id, child.object_id AS part_id, child.holder_id
    FROM museum_object root
    JOIN museum_object child ON child.parent_object_id = root.object_id
    WHERE root.parent_object_id IS NULL
    UNION ALL
    SELECT pt.root_id, child.object_id, child.holder_id
    FROM part_tree pt
    JOIN museum_object child ON child.parent_object_id = pt.part_id
)
SELECT root.object_id, root.title, COUNT(DISTINCT pt.holder_id) AS holder_count
FROM part_tree pt
JOIN museum_object root ON root.object_id = pt.root_id
GROUP BY root.object_id, root.title
HAVING COUNT(DISTINCT pt.holder_id) > 1
ORDER BY root.object_id;
```

**Result on the test fixture:** Statue, holder_count = 3. The vase is correctly absent.

## Q2b: who holds which part

```sql
-- Q2b: every part of each Q2 root, with current holder.
WITH RECURSIVE part_tree AS (
    SELECT root.object_id AS root_id, child.object_id AS part_id, child.holder_id
    FROM museum_object root
    JOIN museum_object child ON child.parent_object_id = root.object_id
    WHERE root.parent_object_id IS NULL
    UNION ALL
    SELECT pt.root_id, child.object_id, child.holder_id
    FROM part_tree pt
    JOIN museum_object child ON child.parent_object_id = pt.part_id
), qualified_roots AS (
    SELECT root_id FROM part_tree GROUP BY root_id
    HAVING COUNT(DISTINCT holder_id) > 1
)
SELECT root.object_id AS root_object_id, root.title AS root_title,
       part.object_id AS part_object_id, part.title AS part_title,
       part.holder_id, holder_party.name AS holder_name
FROM part_tree pt
JOIN qualified_roots qr ON qr.root_id = pt.root_id
JOIN museum_object root ON root.object_id = pt.root_id
JOIN museum_object part ON part.object_id = pt.part_id
LEFT JOIN institution holder_institution ON holder_institution.party_id = part.holder_id
LEFT JOIN party holder_party ON holder_party.party_id = holder_institution.party_id
ORDER BY root.object_id, part.object_id;
```

**Result on the test fixture:** body (Institution A), head (Institution B), eye (Institution C), arm (NULL, unknown).

## Q7: loans and exhibitions per object

![Q7 example](diagrams/mask_tour_q7.png){width=6in}

```sql
-- Q7: loans and DISTINCT exhibitions per object.
-- Convention: the same exhibition reached through two loans counts once,
-- not once per appearance (COUNT(DISTINCT le.exhibition_id)).
SELECT o.object_id, o.title,
       COUNT(DISTINCT l.event_id) AS loan_count,
       COUNT(DISTINCT le.exhibition_id) AS exhibition_count
FROM museum_object o
LEFT JOIN event e ON e.object_id = o.object_id AND e.event_type = 'LOAN'
LEFT JOIN loan l ON l.event_id = e.event_id
LEFT JOIN loan_exhibition le ON le.loan_event_id = l.event_id
GROUP BY o.object_id, o.title
ORDER BY o.object_id;
```

**Result on the test fixture:** Mask = 2 loans and 3 exhibitions; the never-loaned tablet = 0 and 0; every other object = 0 and 0. LEFT JOIN keeps objects with no loans. Q7 counts the exact object that was lent; loans of a part are not added to the whole.

# 7. Awkward cases

| Case | Expected behaviour |
|---|---|
| Fragment of a fragment (statue eye, part of the head) | Q2 reaches it through the recursion. |
| Fragment with no accession number and unknown whereabouts (statue arm) | Stored with NULLs; not counted as a holder. |
| Touring loan at three venues | One loan, three exhibitions. |
| Loan with no exhibition | Counted as a loan only. |
| Whole object with all known parts in one place (vase) | Must not appear in Q2. |
| Never-loaned object | Appears in Q7 with zeros. |

# 8. Known limits

- No history of holders or locations.
- An institution has one base location, so branches are not modelled.
- SQL does not stop a longer cycle (A part of B, B part of A); it only stops an object being its own part.
- Results above come from a small test fixture. They must be run again on the team schema and sample data.

# 9. AI-use note

AI assistants (Muse AI and Claude by Anthropic) were used to draft these sections, the diagrams, the slides, the test fixture, the queries and the notes, starting from the team task plan and Member 1's sections and logical model. The queries were first run by the AI tool on a test fixture in SQLite, then converted to SQL Server T-SQL (the team's common DBMS) and re-run there with the same results. Member 2 is responsible for reviewing this material and being able to explain all of it.
