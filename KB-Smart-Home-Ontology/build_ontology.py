"""Build the Smart Home / IoT ontology in the team plan's working order (section 8).

Each stage adds one member's part on top of the previous one and is saved as its own
RDF/XML file, so the folder holds the same versions the team would hand over in Protégé:

    stage 1  Member 1  classes + disjointness          -> smarthome_v1_classes.owl
    stage 2  Member 2  object properties + characteristics -> smarthome_v2_objprops.owl
    stage 3  Member 3  data properties                  -> smarthome_v3_dataprops.owl
    stage 4  Member 4  individuals + all-different      -> smarthome_v4_individuals.owl
    stage 5  Member 5  restrictions (reasoning-ready)   -> smarthome_v5_reasoning.owl
    final    Member 1  same content as stage 5          -> smarthome_final.owl
    demo     Member 2  final + a 2nd installedIn room    -> demo/smarthome_demo_functional_violation.owl

Run:  python build_ontology.py
"""
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF, RDFS, XSD

BASE = "http://www.semanticweb.org/team/ontologies/smarthome"
SH = Namespace(BASE + "#")
OUT_DIR = Path(__file__).resolve().parent / "ontology"

VERSIONS = {
    1: "smarthome_v1_classes.owl",
    2: "smarthome_v2_objprops.owl",
    3: "smarthome_v3_dataprops.owl",
    4: "smarthome_v4_individuals.owl",
    5: "smarthome_v5_reasoning.owl",
}
FINAL = "smarthome_final.owl"
DEMO_FUNCTIONAL = "smarthome_demo_functional_violation.owl"


# ---------------------------------------------------------------- helpers
def rdf_list(g, items):
    """Create an RDF list (used by unionOf, intersectionOf, members, ...)."""
    head = BNode()
    Collection(g, head, list(items))
    return head


def union_of(g, *classes):
    """Anonymous class 'A or B' (owl:unionOf)."""
    node = BNode()
    g.add((node, RDF.type, OWL.Class))
    g.add((node, OWL.unionOf, rdf_list(g, [SH[c] for c in classes])))
    return node


def add_class(g, name, parent, comment):
    g.add((SH[name], RDF.type, OWL.Class))
    g.add((SH[name], RDFS.label, Literal(name, lang="en")))
    g.add((SH[name], RDFS.comment, Literal(comment, lang="en")))
    if parent:
        g.add((SH[name], RDFS.subClassOf, SH[parent]))


def add_object_property(g, name, domain, range_, comment, characteristics=(),
                        inverse=None, sub_property_of=None):
    """domain / range are a class name or a tuple of names (turned into a union)."""
    p = SH[name]
    g.add((p, RDF.type, OWL.ObjectProperty))
    g.add((p, RDFS.label, Literal(name, lang="en")))
    g.add((p, RDFS.comment, Literal(comment, lang="en")))
    g.add((p, RDFS.domain, union_of(g, *domain) if isinstance(domain, tuple) else SH[domain]))
    g.add((p, RDFS.range, union_of(g, *range_) if isinstance(range_, tuple) else SH[range_]))
    for c in characteristics:  # e.g. OWL.TransitiveProperty
        g.add((p, RDF.type, c))
    if inverse:
        g.add((p, OWL.inverseOf, SH[inverse]))
    if sub_property_of:
        g.add((p, RDFS.subPropertyOf, SH[sub_property_of]))


def add_data_property(g, name, domain, datatype, comment, functional=False):
    p = SH[name]
    g.add((p, RDF.type, OWL.DatatypeProperty))
    g.add((p, RDFS.label, Literal(name, lang="en")))
    g.add((p, RDFS.comment, Literal(comment, lang="en")))
    g.add((p, RDFS.domain, SH[domain]))
    g.add((p, RDFS.range, datatype))
    if functional:
        g.add((p, RDF.type, OWL.FunctionalProperty))


def literal(value):
    """Typed literal with the datatype the design table asks for."""
    if isinstance(value, bool):
        return Literal(value, datatype=XSD.boolean)
    if isinstance(value, int):
        return Literal(value, datatype=XSD.integer)
    if isinstance(value, (float, Decimal)):
        return Literal(Decimal(str(value)), datatype=XSD.decimal)
    if isinstance(value, datetime):
        return Literal(value.isoformat(), datatype=XSD.dateTime)
    return Literal(value, datatype=XSD.string)


def add_individual(g, name, cls, objects=None, data=None):
    """objects: {property: target or [targets]}, data: {property: python value}."""
    i = SH[name]
    g.add((i, RDF.type, OWL.NamedIndividual))
    g.add((i, RDF.type, SH[cls]))
    for prop, targets in (objects or {}).items():
        for t in targets if isinstance(targets, list) else [targets]:
            g.add((i, SH[prop], SH[t]))
    for prop, value in (data or {}).items():
        g.add((i, SH[prop], literal(value)))


def restriction(g, prop, kind, filler, n=None):
    """kind: 'some' | 'only' | 'exactly'. filler: class name or ready-made node."""
    r = BNode()
    g.add((r, RDF.type, OWL.Restriction))
    g.add((r, OWL.onProperty, SH[prop]))
    # BNode is a str subclass, so test for nodes first
    target = filler if isinstance(filler, (BNode, URIRef)) else SH[filler]
    if kind == "some":
        g.add((r, OWL.someValuesFrom, target))
    elif kind == "only":
        g.add((r, OWL.allValuesFrom, target))
    elif kind == "exactly":  # qualified cardinality: exactly n <filler>
        g.add((r, OWL.qualifiedCardinality, Literal(n, datatype=XSD.nonNegativeInteger)))
        g.add((r, OWL.onClass, target))
    else:
        raise ValueError(kind)
    return r


# ---------------------------------------------------------------- stage 1: Member 1
TOP_LEVEL = ["Home", "Room", "Equipment", "Reading", "Alert", "Schedule", "Person"]

CLASSES = [  # (name, parent, comment)
    ("Home", None, "A smart home: the building that contains the rooms."),
    ("Room", None, "A room of the home, e.g. kitchen or bedroom."),
    ("Equipment", None, "Anything installed in a room: devices and sensors."),
    ("Device", "Equipment", "Equipment that acts: lights, thermostats, cameras."),
    ("Light", "Device", "A controllable light."),
    ("Thermostat", "Device", "A device that controls the room temperature."),
    ("Camera", "Device", "A security camera."),
    ("Sensor", "Equipment", "Equipment that measures something and monitors devices."),
    ("MotionSensor", "Sensor", "A sensor that detects motion."),
    ("TemperatureSensor", "Sensor", "A sensor that measures temperature."),
    ("LowBatterySensor", "Sensor",
     "Defined class: a sensor whose battery level is below 20. Members are inferred by the reasoner."),
    ("Reading", None, "A value produced by a sensor at a point in time."),
    ("MotionReading", "Reading", "A reading from a motion sensor."),
    ("TemperatureReading", "Reading", "A reading from a temperature sensor."),
    ("Alert", None, "A warning triggered by a reading."),
    ("Schedule", None, "A time window that devices can follow."),
    ("Person", None, "A person, e.g. the owner of the home."),
]


def stage1_classes(g):
    ont = URIRef(BASE)
    g.add((ont, RDF.type, OWL.Ontology))
    g.add((ont, RDFS.comment, Literal(
        "Smart Home / IoT ontology (KBM Final Project, Project 13): rooms, devices, "
        "sensors, readings, alerts and schedules.", lang="en")))
    for name, parent, comment in CLASSES:
        add_class(g, name, parent, comment)

    # the 7 top-level classes are pairwise disjoint (one AllDisjointClasses axiom)
    axiom = BNode()
    g.add((axiom, RDF.type, OWL.AllDisjointClasses))
    g.add((axiom, OWL.members, rdf_list(g, [SH[c] for c in TOP_LEVEL])))
    # sibling disjointness
    g.add((SH.Device, OWL.disjointWith, SH.Sensor))
    axiom = BNode()
    g.add((axiom, RDF.type, OWL.AllDisjointClasses))
    g.add((axiom, OWL.members, rdf_list(g, [SH.Light, SH.Thermostat, SH.Camera])))
    g.add((SH.MotionSensor, OWL.disjointWith, SH.TemperatureSensor))
    g.add((SH.MotionReading, OWL.disjointWith, SH.TemperatureReading))


# ---------------------------------------------------------------- stage 2: Member 2
def stage2_object_properties(g):
    add_object_property(g, "locatedIn", ("Equipment", "Room"), ("Room", "Home"),
                        "Where something is. Transitive: a device in a room that is in a home is in the home.",
                        characteristics=[OWL.TransitiveProperty])
    add_object_property(g, "installedIn", "Equipment", "Room",
                        "The one room a piece of equipment is installed in. Functional; sub-property of locatedIn.",
                        characteristics=[OWL.FunctionalProperty], sub_property_of="locatedIn")
    add_object_property(g, "monitors", "Sensor", "Device", "A sensor watches a device.",
                        inverse="monitoredBy")
    add_object_property(g, "monitoredBy", "Device", "Sensor", "Inverse of monitors.",
                        inverse="monitors")
    add_object_property(g, "produces", "Sensor", "Reading", "A sensor produces a reading.",
                        inverse="producedBy")
    add_object_property(g, "producedBy", "Reading", "Sensor", "Inverse of produces.",
                        inverse="produces")
    add_object_property(g, "triggers", "Reading", "Alert", "A reading triggers an alert.",
                        inverse="triggeredBy")
    add_object_property(g, "triggeredBy", "Alert", "Reading", "Inverse of triggers.",
                        inverse="triggers")
    add_object_property(g, "followsSchedule", "Device", "Schedule", "A device follows a schedule.")
    add_object_property(g, "adjacentTo", "Room", "Room", "Two rooms next to each other. Symmetric.",
                        characteristics=[OWL.SymmetricProperty])
    add_object_property(g, "hasOwner", "Home", "Person", "The owner of a home.", inverse="owns")
    add_object_property(g, "owns", "Person", "Home", "Inverse of hasOwner.", inverse="hasOwner")


# ---------------------------------------------------------------- stage 3: Member 3
def stage3_data_properties(g):
    rows = [  # (name, domain, range, comment, functional)
        ("batteryLevel", "Sensor", XSD.integer, "Current battery level in percent (0-100).", True),
        ("deviceName", "Equipment", XSD.string, "Human-readable name.", False),
        ("modelNumber", "Equipment", XSD.string, "Manufacturer model number.", False),
        ("installedOn", "Equipment", XSD.dateTime, "When the equipment was installed.", False),
        ("powerConsumption", "Device", XSD.decimal, "Power draw in watts.", False),
        ("isOn", "Device", XSD.boolean, "Whether the device is currently switched on.", False),
        ("brightness", "Light", XSD.integer, "Brightness in percent (0-100).", False),
        ("targetTemperature", "Thermostat", XSD.decimal, "Target temperature in degrees Celsius.", False),
        ("resolution", "Camera", XSD.string, "Video resolution, e.g. 1080p.", False),
        ("readingValue", "Reading", XSD.decimal, "The measured value.", False),
        ("readingTime", "Reading", XSD.dateTime, "When the reading was taken.", False),
        ("severity", "Alert", XSD.string, "Alert severity: low, medium or high.", False),
        ("startHour", "Schedule", XSD.integer, "Hour the schedule starts (0-23).", False),
        ("endHour", "Schedule", XSD.integer, "Hour the schedule ends (0-23).", False),
        ("floorArea", "Room", XSD.decimal, "Floor area in square metres.", False),
        # added so Owner1 has a property assertion of its own (rubric: no empty individuals)
        ("personName", "Person", XSD.string, "Full name of a person.", False),
    ]
    for name, domain, dtype, comment, functional in rows:
        add_data_property(g, name, domain, dtype, comment, functional)


# ---------------------------------------------------------------- stage 4: Member 4
INDIVIDUALS = [  # (name, class, object assertions, data assertions)
    ("Home1", "Home", {"hasOwner": "Owner1"}, {}),
    ("Owner1", "Person", {}, {"personName": "Omar Adel"}),
    ("Kitchen", "Room", {"locatedIn": "Home1", "adjacentTo": "LivingRoom"}, {"floorArea": 14.5}),
    ("LivingRoom", "Room", {"locatedIn": "Home1"}, {"floorArea": 28.0}),
    ("Bedroom", "Room", {"locatedIn": "Home1"}, {"floorArea": 16.0}),
    ("Hallway", "Room", {"locatedIn": "Home1"}, {"floorArea": 8.5}),
    ("KitchenLight", "Light", {"installedIn": "Kitchen"},
     {"deviceName": "Kitchen ceiling light", "modelNumber": "LGT-200", "brightness": 80, "isOn": True,
      "powerConsumption": 9.5, "installedOn": datetime(2025, 1, 10, 10, 0)}),
    ("BedroomLight", "Light", {"installedIn": "Bedroom", "followsSchedule": "NightSchedule"},
     {"deviceName": "Bedroom lamp", "modelNumber": "LGT-110", "brightness": 40, "isOn": False,
      "powerConsumption": 7.0, "installedOn": datetime(2025, 1, 10, 11, 0)}),
    ("LivingRoomThermostat", "Thermostat", {"installedIn": "LivingRoom", "followsSchedule": "NightSchedule"},
     {"deviceName": "Living room thermostat", "modelNumber": "THM-500", "targetTemperature": 22.5,
      "isOn": True, "powerConsumption": 3.2, "installedOn": datetime(2025, 1, 12, 9, 30)}),
    ("HallwayCamera", "Camera", {"installedIn": "Hallway"},
     {"deviceName": "Hallway camera", "modelNumber": "CAM-1080", "resolution": "1080p", "isOn": True,
      "powerConsumption": 4.8, "installedOn": datetime(2025, 1, 15, 14, 0)}),
    ("KitchenMotionSensor", "MotionSensor", {"installedIn": "Kitchen", "monitors": "KitchenLight"},
     {"deviceName": "Kitchen motion sensor", "modelNumber": "MOT-01", "batteryLevel": 15,
      "installedOn": datetime(2025, 1, 10, 10, 30)}),
    ("HallwayMotionSensor", "MotionSensor", {"installedIn": "Hallway", "monitors": "HallwayCamera"},
     {"deviceName": "Hallway motion sensor", "modelNumber": "MOT-01", "batteryLevel": 8,
      "installedOn": datetime(2025, 1, 15, 14, 30)}),
    ("LivingRoomTempSensor", "TemperatureSensor",
     {"installedIn": "LivingRoom", "monitors": "LivingRoomThermostat"},
     {"deviceName": "Living room temperature sensor", "modelNumber": "TMP-20", "batteryLevel": 85,
      "installedOn": datetime(2025, 1, 12, 10, 0)}),
    ("Reading1", "MotionReading", {"producedBy": "KitchenMotionSensor", "triggers": "Alert1"},
     {"readingValue": 1.0, "readingTime": datetime(2025, 3, 1, 2, 14)}),
    ("Reading2", "TemperatureReading", {"producedBy": "LivingRoomTempSensor", "triggers": "Alert2"},
     {"readingValue": 31.0, "readingTime": datetime(2025, 3, 1, 15, 40)}),
    ("Alert1", "Alert", {}, {"severity": "high"}),
    ("Alert2", "Alert", {}, {"severity": "medium"}),
    ("NightSchedule", "Schedule", {}, {"startHour": 22, "endHour": 6}),
]
# Not asserted on purpose (the reasoner must infer them): devices locatedIn Home1,
# monitoredBy, LivingRoom adjacentTo Kitchen, produces, triggeredBy, owns, LowBatterySensor.


def stage4_individuals(g):
    for name, cls, objects, data in INDIVIDUALS:
        add_individual(g, name, cls, objects, data)
    # Edit -> Make all individuals different (needed for the Functional demo)
    axiom = BNode()
    g.add((axiom, RDF.type, OWL.AllDifferent))
    g.add((axiom, OWL.distinctMembers, rdf_list(g, [SH[i[0]] for i in INDIVIDUALS])))


# ---------------------------------------------------------------- stage 5: Member 5
def stage5_restrictions(g):
    # 1. cardinality: every piece of equipment is installed in exactly one room
    g.add((SH.Equipment, RDFS.subClassOf, restriction(g, "installedIn", "exactly", "Room", n=1)))
    # 2. existential: every thermostat follows some schedule
    g.add((SH.Thermostat, RDFS.subClassOf, restriction(g, "followsSchedule", "some", "Schedule")))
    # 3. universal: devices follow only schedules
    g.add((SH.Device, RDFS.subClassOf, restriction(g, "followsSchedule", "only", "Schedule")))
    # 4. existential: every alert is triggered by some reading
    g.add((SH.Alert, RDFS.subClassOf, restriction(g, "triggeredBy", "some", "Reading")))
    # 5. defined class: LowBatterySensor == Sensor and (batteryLevel some xsd:integer[< 20])
    facet = BNode()
    g.add((facet, XSD.maxExclusive, Literal(20, datatype=XSD.integer)))
    below_20 = BNode()
    g.add((below_20, RDF.type, RDFS.Datatype))
    g.add((below_20, OWL.onDatatype, XSD.integer))
    g.add((below_20, OWL.withRestrictions, rdf_list(g, [facet])))
    definition = BNode()
    g.add((definition, RDF.type, OWL.Class))
    g.add((definition, OWL.intersectionOf, rdf_list(
        g, [SH.Sensor, restriction(g, "batteryLevel", "some", below_20)])))
    g.add((SH.LowBatterySensor, OWL.equivalentClass, definition))


STAGES = [stage1_classes, stage2_object_properties, stage3_data_properties,
          stage4_individuals, stage5_restrictions]


def build(stage, version=None):
    """Return the graph with every member's part up to and including `stage` (1-5)."""
    g = Graph()
    g.bind("smarthome", SH)
    g.bind("owl", OWL)
    g.bind("xsd", XSD)
    for step in STAGES[:stage]:
        step(g)
    g.add((URIRef(BASE), OWL.versionInfo, Literal(version or f"v{stage}")))
    return g


def main():
    OUT_DIR.mkdir(exist_ok=True)
    for stage, filename in VERSIONS.items():
        g = build(stage)
        g.serialize(OUT_DIR / filename, format="xml")
        print(f"{filename:32s} {len(g):4d} triples")
    build(5, "final").serialize(OUT_DIR / FINAL, format="xml")
    print(f"{FINAL:32s} (same as v5)")

    # Member 2's Functional demo (M2-04): a second installedIn room for KitchenLight.
    # installedIn is Functional, so Kitchen and Bedroom would have to be the same individual,
    # but all individuals are different -> HermiT reports the ontology as INCONSISTENT.
    demo = build(5, "demo: functional violation (inconsistent on purpose)")
    demo.add((SH.KitchenLight, SH.installedIn, SH.Bedroom))
    (OUT_DIR / "demo").mkdir(exist_ok=True)
    demo.serialize(OUT_DIR / "demo" / DEMO_FUNCTIONAL, format="xml")
    print(f"demo/{DEMO_FUNCTIONAL} (inconsistent on purpose)")


if __name__ == "__main__":
    main()
