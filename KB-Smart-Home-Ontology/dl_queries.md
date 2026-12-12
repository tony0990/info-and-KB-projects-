# DL Queries (Member 5): run in Protégé

DL Query **does** run inside Protégé. Only SPARQL runs outside, through `run_sparql.py`.

## How to run (Rubric 6: "Run HermiT with a consistent result and run at least 2 DL Queries, including one showing an inferred result")

1. Open `ontology/smarthome_final.owl` in Protégé 5.5 or 5.6.
2. **Reasoner → HermiT → Start reasoner.** No red "inconsistent" dialog should appear. Take the consistency screenshot.
3. **Window → Tabs → DL Query**.
4. On the right, tick **Instances** (and **Direct subclasses** / **Subclasses** if you want the class side too).
5. Paste one query, click **Execute**, and take a screenshot. Do the same for each query.
6. Inferred results show with a **yellow background** in Protégé. Point these out in the report.

The queries use Manchester syntax with the names exactly as in the ontology. Every class and property also has an `rdfs:label` equal to its name, so they work whether Protégé renders by name or by label.

## Required queries (from the team plan, section 7)

| # | Query (paste as is) | Expected instances | Asserted or inferred |
|---|---|---|---|
| DL1 | `Device and installedIn value Kitchen` | KitchenLight | asserted |
| DL2 | `Device and locatedIn value Home1` | KitchenLight, BedroomLight, LivingRoomThermostat, HallwayCamera | **inferred**: `installedIn` ⊑ `locatedIn`, the rooms are `locatedIn Home1`, and `locatedIn` is Transitive |
| DL3 | `Sensor and monitors some Device` | KitchenMotionSensor, HallwayMotionSensor, LivingRoomTempSensor | asserted |
| DL4 | `LowBatterySensor` | KitchenMotionSensor (15), HallwayMotionSensor (8) | **inferred**: defined class `Sensor and (batteryLevel some xsd:integer[< 20])`; no individual is typed LowBatterySensor |

These cover the two Project 13 requirements:
- *"Find the devices installed in a specific room such as the kitchen; the transitive locatedIn property also places every device in the home."* (DL1, DL2)
- *"Find sensors that monitor at least one device; the reasoner can classify low-battery sensors."* (DL3, DL4)

## Extra queries (each one shows a property characteristic in use, for Member 2's screenshots, M2-04)

| # | Query | Expected instances | What it shows |
|---|---|---|---|
| DL5 | `Room and adjacentTo value Kitchen` | LivingRoom | **Symmetric**: only `Kitchen adjacentTo LivingRoom` is asserted |
| DL6 | `Device and monitoredBy some Sensor` | KitchenLight, HallwayCamera, LivingRoomThermostat | **Inverse**: only `monitors` is asserted, never `monitoredBy` |
| DL7 | `Device and monitoredBy some LowBatterySensor` | KitchenLight, HallwayCamera | inverse + defined class together: devices whose sensor needs a new battery |
| DL8 | `Alert and triggeredBy some MotionReading` | Alert1 | **Inverse**: `triggeredBy` comes from `Reading1 triggers Alert1` |
| DL9 | `Person and owns some Home` | Owner1 | **Inverse**: `owns` comes from `Home1 hasOwner Owner1` |

## Seeing an inference on one individual (screenshots for M2-04)

After the reasoner runs, select the individual in the **Individuals** tab. Inferred facts appear in yellow in the Property assertions view:

| Characteristic | Individual | Look for (inferred, yellow) |
|---|---|---|
| Transitive (`locatedIn`) | KitchenLight | `locatedIn Home1` |
| Symmetric (`adjacentTo`) | LivingRoom | `adjacentTo Kitchen` |
| Inverse (`monitors`/`monitoredBy`) | LivingRoomThermostat | `monitoredBy LivingRoomTempSensor` |
| Functional (`installedIn`) | open `ontology/demo/smarthome_demo_functional_violation.owl` and start HermiT | Protégé says the ontology is **inconsistent**. Click *Explain*: KitchenLight `installedIn` Kitchen and Bedroom, `installedIn` is Functional, and the two rooms are different individuals |

To do the Functional demo live instead, follow these steps in the final file:

1. In the Individuals tab, select KitchenLight.
2. Under Object property assertions, click **+** and add `installedIn Bedroom`.
3. Start HermiT. Protégé reports the ontology as inconsistent.
4. Click Explain and take a screenshot.
5. **Remove the assertion again and don't save it.**

## If HermiT says "inconsistent" on the final file (M5-04)

Click **Explain** and fix the cause. The usual causes are covered in the plan's Pitfalls:

- `locatedIn` domain without Room, which makes Rooms into Equipment, and those two classes are disjoint.
- Functional ticked on `locatedIn`.
- A second `installedIn` room.
- A literal typed with the wrong datatype, for example `"15"^^xsd:string` for batteryLevel.

The shipped file is consistent. This was checked with HermiT 1.4.5 through the OWL API, the same parser Protégé uses.
