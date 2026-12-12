# Smart Home / IoT Ontology: KBM Final Project (Project 13)

*Team: Member 1 … Member 6 (add names) · Protégé 5.x + HermiT · ontology file: `smarthome_final.owl` (RDF/XML)*

> Draft text for the 3–5 page report. Each `[SCREENSHOT: …]` marks a Protégé screenshot to paste in. Export to PDF when done (M1-07).

## 1. Scenario (Member 1)

A smart home has rooms equipped with devices (lights, thermostats, cameras) and sensors that monitor them. A motion or temperature reading can trigger an alert, and devices can follow schedules.

The ontology answers the owner's two questions:

- *which devices are in a given room?*
- *which sensors have a low battery?*

It also lets the reasoner derive facts nobody typed in. Every device is placed in the home through the transitive `locatedIn`, rooms are adjacent in both directions, and low-battery sensors are classified automatically.

## 2. Class hierarchy (Member 1)

There are 17 named classes. The 7 top-level classes are **Home, Room, Equipment, Reading, Alert, Schedule** and **Person**:

- `Equipment` splits into `Device` (Light, Thermostat, Camera) and `Sensor` (MotionSensor, TemperatureSensor, LowBatterySensor).
- `Reading` splits into MotionReading and TemperatureReading.

**Disjointness:**

- The 7 top-level classes are pairwise disjoint (one AllDisjointClasses axiom).
- So are the siblings: Device/Sensor, Light/Thermostat/Camera, MotionSensor/TemperatureSensor and MotionReading/TemperatureReading.
- `LowBatterySensor` is intentionally not disjoint with anything, because a motion sensor can also have a low battery.

[SCREENSHOT: class hierarchy, asserted] [SCREENSHOT: class hierarchy, inferred (LowBatterySensor under Sensor)]

## 3. Properties (Members 2 and 3)

### 3a. Object properties (12, including 4 inverse pairs)

| Property | Domain | Range | Characteristic | Inverse |
|---|---|---|---|---|
| locatedIn | Equipment or Room | Room or Home | Transitive | — |
| installedIn | Equipment | Room | Functional; sub-property of locatedIn | — |
| monitors / monitoredBy | Sensor / Device | Device / Sensor | — | each other |
| produces / producedBy | Sensor / Reading | Reading / Sensor | — | each other |
| triggers / triggeredBy | Reading / Alert | Alert / Reading | — | each other |
| followsSchedule | Device | Schedule | — | — |
| adjacentTo | Room | Room | Symmetric | — |
| hasOwner / owns | Home / Person | Person / Home | — | each other |

The domain of `locatedIn` includes Room because rooms are `locatedIn` the home. With the domain set to Equipment only, every room would become Equipment, which is disjoint with Room, and the ontology would be inconsistent.

Functional is set on the sub-property `installedIn` and never on the Transitive `locatedIn`. OWL 2 DL forbids a property that is both Transitive and Functional, and forbids Transitive properties in cardinality restrictions.

**Characteristics in use** (asserted → inferred by HermiT):

| Characteristic | Asserted | Inferred |
|---|---|---|
| Transitive (`locatedIn`) | KitchenLight installedIn Kitchen; Kitchen locatedIn Home1 | **KitchenLight locatedIn Home1** |
| Symmetric (`adjacentTo`) | Kitchen adjacentTo LivingRoom | **LivingRoom adjacentTo Kitchen** |
| Inverse (`monitors`) | LivingRoomTempSensor monitors LivingRoomThermostat | **LivingRoomThermostat monitoredBy LivingRoomTempSensor** |
| Functional (`installedIn`) | add KitchenLight installedIn Bedroom (demo file) | **ontology inconsistent**: Kitchen and Bedroom would have to be the same, but all individuals are different |

[SCREENSHOT: object property tree] [SCREENSHOT ×4: the inferred results above, yellow in Protégé; Functional = inconsistency + Explain]

### 3b. Data properties (16)

| Property | Domain | Range | | Property | Domain | Range |
|---|---|---|---|---|---|---|
| batteryLevel (Functional) | Sensor | xsd:integer | | targetTemperature | Thermostat | xsd:decimal |
| deviceName | Equipment | xsd:string | | resolution | Camera | xsd:string |
| modelNumber | Equipment | xsd:string | | readingValue | Reading | xsd:decimal |
| installedOn | Equipment | xsd:dateTime | | readingTime | Reading | xsd:dateTime |
| powerConsumption | Device | xsd:decimal | | severity | Alert | xsd:string |
| isOn | Device | xsd:boolean | | startHour, endHour | Schedule | xsd:integer |
| brightness | Light | xsd:integer | | floorArea | Room | xsd:decimal |
| personName | Person | xsd:string | | | | |

Dates use `xsd:dateTime`, because `xsd:date` is not an OWL 2 datatype. Numbers are typed `xsd:integer` or `xsd:decimal`, so SPARQL FILTERs and the `xsd:integer[< 20]` restriction compare them correctly.

[SCREENSHOT: data property list with ranges]

## 4. Individuals overview (Member 4)

There are 18 individuals. Each is typed and has property assertions, and all are declared different.

| Individual | Type | Key assertions |
|---|---|---|
| Home1 | Home | hasOwner Owner1 |
| Owner1 | Person | personName "Omar Adel" |
| Kitchen, LivingRoom, Bedroom, Hallway | Room | locatedIn Home1, floorArea; Kitchen adjacentTo LivingRoom |
| KitchenLight | Light | installedIn Kitchen, brightness 80, isOn true |
| BedroomLight | Light | installedIn Bedroom, followsSchedule NightSchedule |
| LivingRoomThermostat | Thermostat | installedIn LivingRoom, targetTemperature 22.5, followsSchedule NightSchedule |
| HallwayCamera | Camera | installedIn Hallway, resolution "1080p" |
| KitchenMotionSensor | MotionSensor | installedIn Kitchen, monitors KitchenLight, batteryLevel 15 |
| HallwayMotionSensor | MotionSensor | installedIn Hallway, monitors HallwayCamera, batteryLevel 8 |
| LivingRoomTempSensor | TemperatureSensor | installedIn LivingRoom, monitors LivingRoomThermostat, batteryLevel 85 |
| Reading1 | MotionReading | producedBy KitchenMotionSensor, triggers Alert1, readingTime |
| Reading2 | TemperatureReading | producedBy LivingRoomTempSensor, readingValue 31.0, triggers Alert2 |
| Alert1, Alert2 | Alert | severity high / medium |
| NightSchedule | Schedule | startHour 22, endHour 6 |

Equipment also has deviceName, modelNumber, installedOn and powerConsumption.

Some facts are deliberately **not** asserted, so the reasoner has to derive them:

- `locatedIn Home1` on devices
- `monitoredBy`, `produces`, `triggeredBy` and `owns`
- `LivingRoom adjacentTo Kitchen`
- the `LowBatterySensor` type

[SCREENSHOT: individuals list + KitchenMotionSensor]

## 5. Restrictions (Member 5)

| Class | Description | Kind | Meaning |
|---|---|---|---|
| Equipment | SubClassOf `installedIn exactly 1 Room` | cardinality | each device and sensor sits in exactly one room |
| Thermostat | SubClassOf `followsSchedule some Schedule` | existential | every thermostat follows a schedule |
| Device | SubClassOf `followsSchedule only Schedule` | universal | a device can only follow schedules |
| Alert | SubClassOf `triggeredBy some Reading` | existential | no alert without a reading |
| LowBatterySensor | EquivalentTo `Sensor and (batteryLevel some xsd:integer[< 20])` | defined class | the reasoner classifies low-battery sensors |

[SCREENSHOT: class descriptions]

## 6. Reasoner and DL Query (Member 5)

HermiT runs with a **consistent** result and finds no unsatisfiable classes. [SCREENSHOT: reasoner running, no inconsistency]

| DL Query | Result | Inferred? |
|---|---|---|
| `Device and installedIn value Kitchen` | KitchenLight | no |
| `Device and locatedIn value Home1` | KitchenLight, BedroomLight, LivingRoomThermostat, HallwayCamera | **yes**: transitivity |
| `Sensor and monitors some Device` | all 3 sensors | no |
| `LowBatterySensor` | KitchenMotionSensor, HallwayMotionSensor | **yes**: defined class |

[SCREENSHOT ×4: DL Query tab with each result]

## 7. SPARQL (Member 6)

The queries are run with `python run_sparql.py`, which uses rdflib's SPARQL 1.1 engine on `smarthome_final.owl`. The query text is in `sparql/*.rq`, with this prefix:

`PREFIX sh: <http://www.semanticweb.org/team/ontologies/smarthome#>`

**Q1: devices installed in the kitchen**

```sparql
SELECT ?device ?type ?name WHERE {
  ?device sh:installedIn sh:Kitchen ; rdf:type ?type .
  ?type rdfs:subClassOf* sh:Device .
  OPTIONAL { ?device sh:deviceName ?name }
}
```

Result: KitchenLight, Light, "Kitchen ceiling light"

**Q2 (FILTER): sensors with a low battery**

```sparql
SELECT ?sensor ?level ?room WHERE {
  ?sensor sh:batteryLevel ?level ; sh:installedIn ?room .
  FILTER (?level < 20)
} ORDER BY ?level
```

| sensor | level | room |
|---|---|---|
| HallwayMotionSensor | 8 | Hallway |
| KitchenMotionSensor | 15 | Kitchen |

**Q3 (aggregate): equipment per room**

```sparql
SELECT ?room (COUNT(?item) AS ?items) WHERE { ?item sh:installedIn ?room . }
GROUP BY ?room ORDER BY DESC(?items) ?room
```

| room | items |
|---|---|
| Hallway | 2 |
| Kitchen | 2 |
| LivingRoom | 2 |
| Bedroom | 1 |

Two more queries are included:

- **Q4** joins each alert to its reading, its sensor and its room: Alert1 high / Reading1 / KitchenMotionSensor / Kitchen and Alert2 medium / Reading2 / LivingRoomTempSensor / LivingRoom.
- **Q5** lists the devices `locatedIn Home1`. It returns 0 rows on the asserted facts and all 4 devices with `--reason`, which shows that plain SPARQL sees only asserted triples.

[SCREENSHOT: terminal output of `python run_sparql.py`]

## 8. Visualization (Member 6)

The OntoGraf view shows classes (Equipment, Device, Sensor, Room), object properties as arcs, and the individuals.

[SCREENSHOT: OntoGraf] (Optional: a WebVOWL view, or `figures/instance_graph.png` as a supporting figure.)
