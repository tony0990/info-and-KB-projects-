# Smart Home / IoT Ontology: KBM Final Project (Project 13)

Every part of the 6-member plan in `Smart Home Ontology Tasks.pdf` is done. The full walkthrough is in **`project_workflow.ipynb`**.

## Open in Protégé
Open **`ontology/smarthome_final.owl`** in Protégé 5.5 or 5.6. This is the file to submit.

| Step | In Protégé |
|---|---|
| Reasoner | Reasoner → HermiT → Start reasoner (the result is consistent) |
| DL Query | Window → Tabs → DL Query. Paste the queries from `dl_queries.md` |
| Visualization | Window → Tabs → OntoGraf |
| Functional demo | open `ontology/demo/smarthome_demo_functional_violation.owl` and start HermiT. The result is inconsistent on purpose; click Explain |

**Using Protégé 4.3?** See [`protege_4.3_guide.md`](protege_4.3_guide.md). The ontology works there as it is; the guide explains the graph tabs (OntoGraf vs OWLViz/Graphviz).

The versions handed between members are `ontology/smarthome_v1_classes.owl` … `smarthome_v5_reasoning.owl`.

## Run in Python
```
pip install -r requirements.txt
python run_sparql.py            # SPARQL Q1–Q5 on the asserted facts
python run_sparql.py --reason   # run HermiT first (needs Java), then query the inferred facts too
python build_ontology.py        # rebuild every .owl file (overwrites edits made in Protégé)
```
The notebook re-checks every rubric item with `assert`s. Use *Restart & Run All*.

## Files
| File | Purpose |
|---|---|
| `build_ontology.py` | builds the ontology stage by stage (one stage per member) and saves v1–v5, the final file and the demo file |
| `run_sparql.py`, `sparql/*.rq` | the SPARQL queries and their runner (Protégé's SPARQL tab is not used) |
| `dl_queries.md` | the DL Queries for Protégé, with the expected results |
| `project_workflow.ipynb` | explains and checks every part: classes, properties, individuals, restrictions, reasoner, DL Query, SPARQL and visualization |
| `report/report_draft.md` | report text with screenshot placeholders. `report/figures/instance_graph.png` is a supporting figure |
