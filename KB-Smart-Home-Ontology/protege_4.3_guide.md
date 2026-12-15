# Using the project on Protégé 4.3

The ontology works on Protégé 4.3 as it is. It was tested with 4.3's own HermiT 1.3.8, OWL API 3.4.2 and Java 6:

- `smarthome_final.owl` is **consistent**.
- `LowBatterySensor` is classified under `Sensor`.
- The Functional demo file is **inconsistent** on purpose.

The only problem on 4.3 is the graph tabs.

## Why the graph showed an error

Protégé 4.3 has two graph tabs:

| Tab | Needs | Shows | Rubric 9? |
|---|---|---|---|
| **OntoGraf** | nothing extra | classes, **individuals** and object-property arcs | **yes**: use this one for the screenshot |
| **OWLViz** | the external program **Graphviz** (`dot.exe`) | the class hierarchy only (no individuals) | no |

The error came from **OWLViz**. The log (`%USERPROFILE%\.Protege\logs\`) shows:

```
ERROR Cannot run program "C:\Program": CreateProcess error=2
ERROR ... OWLViz could not find the DOT application
```

Graphviz wasn't installed. Even when it is, Protégé 4.3 cuts the path at the first space, so `C:\Program Files\Graphviz\...` never works.

## Fix 1: OntoGraf, the graph for the report (no install needed)

OntoGraf starts almost empty. It only draws the nodes you expand, which is why the graph looks "not complete".

1. Open `ontology/smarthome_final.owl`.
2. Open **Window → Tabs → OntoGraf**.
3. In OntoGraf's class tree on the left, click **Thing**.
4. **Double-click** `Thing` in the canvas, then double-click `Equipment`, `Device`, `Sensor`, `Room`, `Reading` and `Alert`. Their subclasses and individuals appear; individuals are the purple diamonds.
5. Double-click a few individuals, such as `KitchenLight`, `KitchenMotionSensor`, `Kitchen` and `Home1`. Their property arcs appear: `installedIn`, `monitors`, `locatedIn`, `adjacentTo` and so on.
6. In the **Arc Types** drop-down at the top, make sure every relation is ticked.
7. Choose a layout button in the toolbar (radial or tree) so nothing overlaps.
8. Take the screenshot.

If OntoGraf stops responding while expanding, close the tab (Window → Tabs → untick OntoGraf), open it again, and expand fewer nodes at once.

## Fix 2: make OWLViz work (optional)

1. In PowerShell, in the project folder, run:
   ```powershell
   powershell -ExecutionPolicy Bypass -File tools\setup_graphviz.ps1
   ```
   This downloads Graphviz (about 15 MB, from the official gitlab.com release) into **`C:\Graphviz`**, a folder without spaces.
2. In Protégé, open **File → Preferences → OWLViz** and set the DOT path to:
   ```
   C:\Graphviz\bin\dot.exe
   ```
3. Restart Protégé.

If you don't need OWLViz, close the **OWLViz** tab instead (Window → Tabs → untick OWLViz) and the errors stop.

## The rest on 4.3

| Task | Protégé 4.3 |
|---|---|
| Reasoner | **Reasoner → HermiT 1.3.8**, then **Reasoner → Start reasoner** |
| Inferred class hierarchy | Classes tab: the **Inferred class hierarchy** view, or **Window → Views → Class views → Inferred class hierarchy** |
| DL Query | **Window → Tabs → DL Query**. Tick *Instances* and paste the queries from `dl_queries.md` |
| SPARQL | not in Protégé. Run `python run_sparql.py` (see the README) |
| Saving | **File → Save as → RDF/XML** |
