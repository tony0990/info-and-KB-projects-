"""Run the project's SPARQL queries (sparql/*.rq) against the Smart Home ontology.

Protégé's SPARQL tab is not used: this script loads the .owl file with rdflib and runs
each query file, printing the query text and its result table (rubric 7: "Query text and
results").

    python run_sparql.py                 # all queries on the asserted facts
    python run_sparql.py --reason        # run HermiT first, then query asserted + inferred facts
    python run_sparql.py q2 q3           # only the queries whose file name starts with q2 / q3
    python run_sparql.py --owl other.owl # another ontology file

Without --reason the queries see only what is written in the file (like Protégé's SPARQL tab);
q5 then returns 0 rows on purpose. With --reason, HermiT (through owlready2, needs Java)
adds the inferred facts first, so q5 returns the 4 devices placed in Home1 by transitivity.
"""
import argparse
import sys
from pathlib import Path

from rdflib import Graph, Literal, URIRef

ROOT = Path(__file__).resolve().parent
DEFAULT_OWL = ROOT / "ontology" / "smarthome_final.owl"
QUERY_DIR = ROOT / "sparql"


def load_graph(owl_path, reason=False):
    """Return an rdflib Graph of the ontology; with reason=True it also holds HermiT's inferences."""
    if not reason:
        return Graph().parse(owl_path, format="xml")

    import owlready2  # only needed for --reason

    world = owlready2.World()  # a private world, so nothing leaks into other runs
    onto = world.get_ontology(str(Path(owl_path).resolve())).load()
    with onto:
        owlready2.sync_reasoner_hermit(world, infer_property_values=True, debug=0)
    return world.as_rdflib_graph()


def short(term):
    """Readable cell: local name for IRIs, plain value for literals."""
    if isinstance(term, URIRef):
        return term.split("#")[-1]
    if isinstance(term, Literal):
        return str(term)
    return "" if term is None else str(term)


def run_query(graph, query_text):
    """Run one SPARQL query; return (column names, rows as lists of strings)."""
    result = graph.query(query_text)
    columns = [str(v) for v in result.vars]
    rows = [[short(cell) for cell in row] for row in result]
    return columns, rows


def format_table(columns, rows):
    widths = [max([len(c)] + [len(r[i]) for r in rows]) for i, c in enumerate(columns)]
    line = lambda cells: " | ".join(c.ljust(w) for c, w in zip(cells, widths))
    out = [line(columns), "-+-".join("-" * w for w in widths)]
    out += [line(r) for r in rows] or ["(no rows)"]
    return "\n".join(out)


def query_files(selected=()):
    files = sorted(QUERY_DIR.glob("*.rq"))
    if selected:
        files = [f for f in files if any(f.name.startswith(s) for s in selected)]
    return files


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("queries", nargs="*", help="query file prefixes, e.g. q1 q2 (default: all)")
    parser.add_argument("--owl", default=DEFAULT_OWL, help="ontology file (RDF/XML)")
    parser.add_argument("--reason", action="store_true", help="run HermiT first and query inferred facts too")
    args = parser.parse_args(argv)

    files = query_files(args.queries)
    if not files:
        sys.exit(f"No query files match {args.queries} in {QUERY_DIR}")

    graph = load_graph(args.owl, reason=args.reason)
    mode = "asserted + inferred (HermiT)" if args.reason else "asserted facts only"
    print(f"Ontology: {args.owl}\nMode: {mode}\n")

    for f in files:
        text = f.read_text(encoding="utf-8")
        columns, rows = run_query(graph, text)
        print("=" * 78)
        print(f"{f.name}\n")
        print(text.strip(), "\n")
        print(format_table(columns, rows))
        print(f"\n{len(rows)} row(s)\n")


if __name__ == "__main__":
    main()
