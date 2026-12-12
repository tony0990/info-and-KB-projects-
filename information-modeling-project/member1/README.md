# Member 1: team lead, story, E-R diagram

Museum Provenance (Idea 4). Tasks M1-01 to M1-09.

| File | What it is | Open with |
|---|---|---|
| `Member1_Guide.pdf` | **Start here.** Tasks, solution-document text, the diagram, the presentation script, Q&A, surprise-change drills, query review, final checklist (24 pages). | any PDF viewer |
| `Member1_Slides.pdf` | Slides for Parts 1, 2 and 8, plus one backup slide (16:9). | any PDF viewer |
| `Member1_Solution_Sections.docx` | Member 1's solution-document sections, ready to merge into the team document. | Word / Google Docs |
| `diagrams/er_diagram.drawio` | Editable E-R diagram, two pages: Crow's Foot and Chen. | https://app.diagrams.net |
| `diagrams/er_diagram_crowsfoot.png`, `er_diagram_chen.png` | Exported images. | image viewer |
| `diagrams/er_diagram.mmd` | The same model in Mermaid. | https://mermaid.live |
| `diagrams/logical_model.dbml` | The 17-table logical model, for Member 5 to check against. | https://dbdiagram.io/d |
| `tools/` | Scripts that generate everything above from `content.py` and `build_diagrams.py`. | Python 3 |

## Websites for the diagram files

- **app.diagrams.net**: open, edit and export `.drawio` (Open Existing Diagram → Device). The notations are tabs at the bottom.
- **viewer.diagrams.net**: read-only view of a `.drawio` file.
- **draw.io Desktop** (github.com/jgraph/drawio-desktop/releases): the same editor offline.
- **VS Code "Draw.io Integration"** extension (hediet.vscode-drawio): edit `.drawio` inside VS Code.
- **mermaid.live**: paste `er_diagram.mmd`.
- **dbdiagram.io**: paste `logical_model.dbml`.
- **erdplus.com**: only if the course requires ERDPlus; redraw from the Chen page (it cannot import `.drawio`).

## Rebuild after a change

```
python tools/build_all.py
```

Needs Python 3 with PyMuPDF, Pillow and python-docx, plus Google Chrome (or Edge). Text lives in `tools/content.py`; boxes and lines in `tools/build_diagrams.py`; the guide layout in `tools/guide.html`.
