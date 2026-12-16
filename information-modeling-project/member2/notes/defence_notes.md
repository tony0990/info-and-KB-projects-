# Member 2: presentation script and defence notes

## Script (about 1.5 minutes)

"I cover objects, locations, loans and exhibitions. The key idea is that a fragment is still an object. The statue, its head, and the eye that is part of the head are all objects linked by a recursive part-of relationship, so each part can have its own holder and location. Holder is not owner: the holder keeps the object now, while ownership periods are a separate part of the model. Locations form a hierarchy from country down to room. A loan has a lender and a borrower and never changes ownership. One touring loan can visit several exhibitions, so loan and exhibition are many-to-many. Q2 walks the part tree to find parts held by different institutions, and Q7 counts distinct loans and exhibitions, including objects with zero."

## Queries line by line

**Q2.** (1) The first SELECT takes the direct children of root objects. (2) `root_id` remembers the whole object. (3) `UNION ALL` adds children of parts already found. (4) `GROUP BY` root. (5) `COUNT(DISTINCT holder_id)` ignores NULL. (6) `HAVING > 1` keeps roots split between institutions.

**Q2b.** Same tree. `qualified_roots` picks the roots that pass Q2, then every part is listed. `LEFT JOIN` keeps the part with no holder.

**Q7.** Start from all objects. `LEFT JOIN` event (LOAN only), loan and loan_exhibition. `COUNT(DISTINCT ...)` is needed because a touring loan produces one joined row per exhibition.

## Likely questions

- **Why is a fragment an OBJECT?** It can be held, located, lent and restored on its own.
- **Why recursion?** Parts can contain parts to any depth.
- **Owner, holder, location?** Legal ownership during a period; institution keeping it now; physical place.
- **Lender and borrower?** The lender gives (any PARTY); the borrower receives (INSTITUTION). An exhibition is neither.
- **Why is the NULL holder not counted?** Unknown is not evidence of a different institution.
- **Why start only at roots?** So the eye is listed once under the statue, not again under the head.
- **Why LEFT JOIN?** Never-loaned objects must appear with 0 and 0.
- **Weakest point?** No custody history, and one base location per institution.

## Surprise-change drills

| New rule | What changes |
|---|---|
| Keep holder history | New custody-period entity between OBJECT and INSTITUTION with start and end; Q2 filters on the open row. |
| One loan covers several objects | LOAN to OBJECT becomes many-to-many (new loan_object table); Q7 joins change. |
| Institutions have branches | New link between INSTITUTION and LOCATION; #21 becomes many-to-many. |
| One exhibition tours several venues | #19 becomes many-to-many, with dates on the link. |
| Two institutions share a part | #9 becomes many-to-many; Q2 counts through the link table. |
