# How the guardians talk to each other

[Blattwächter](https://github.com/DanStasiak/blattwaechter) (plants), [Wasserwächter](https://github.com/DanStasiak/wasserwaechter) (water), [Luftwächter](https://github.com/DanStasiak/luftwaechter-ha) (air), [Spawächter](https://github.com/DanStasiak/spawaechter) (hot tub) and [Stromwächter](https://github.com/DanStasiak/stromwaechter) (electricity) work alone. If more than one is installed, they read each other through normal Home Assistant entities and events. There is nothing to switch on, no cloud, and none of them needs the others.

This page is the common language, version 1. Any other integration or template may use it too.

## Rules
- An entity that others may read has the attribute `guardian` with the domain of its integration. Look for that attribute, never for an entity id: people rename entities.
- An entity that is missing, `unavailable` or without the attribute means: this guardian has nothing to say. Work as if it were not installed.
- Only one guardian alerts about one thing. The others may show it.
- Guardians advise. A message from another guardian never switches a device.
- New attributes may be added. The ones below keep their meaning.

## Plants: `guardian: blattwaechter`
The **attention** binary sensor of each running planting.

| Attribute | Meaning |
|---|---|
| `planting` | id of the planting, for example `tomato.g1` |
| `phase` | `growing`, `harvested`, `drying`, `storage` |
| `growth` | how it looks while it grows: `seedling`, `young`, `stretch`, `flower`, `bud` or `ripe`; nothing once harvested |
| `room` | id of the area the planting stands or hangs in: the one chosen in its settings, else from its sensors |
| `water_line` | the dry limit of the plant in percent, if one is set |
| `reasons` | what Blattwächter itself warns about |
| `water` | what the linked zones of Wasserwächter say |
| `drying` | `humidity`, `limit`, `room` and `advice` while a harvest dries |

Event `blattwaechter_phase_changed` with `planting`, `from` and `to`. Here `to` can also be `finished` or `failed`; the entities of such a planting are gone.

## Water: `guardian: wasserwaechter`
The **attention** binary sensor of each zone.

| Attribute | Meaning |
|---|---|
| `zone`, `zone_name` | id and name of the zone |
| `planting` | the linked planting of Blattwächter, or nothing |
| `reasons`, `level` | the warnings, and good, fair or poor |
| `dry_probe` | the moisture probe this zone alerts about when it is dry; nothing while it rests |
| `harvested` | the zone rests because its planting is harvested |
| `room` | id of the area of a pot, from its probe or outlet; nothing for the garden |
| `start` | the dry limit of the zone in percent |
| `dry_at` | when the soil will reach it, learned from how it dried before; nothing while unknown |
| `wet_hours` | how long the soil has been at or above the stop value |
| `last_watered` | when the newest finished watering began |
| `last_waterings` | up to five of them: `start`, `minutes`, `presses`, `litres`, `before`, `after`, `result` |

Events `wasserwaechter_warning` and `wasserwaechter_watered`.

## Air: `guardian: luftwaechter`
The sensor of each **room**.

| Attribute | Meaning |
|---|---|
| `room`, `room_name` | id of the area in Home Assistant, and its name |
| `humidity`, `temperature`, `co2` | the readings of the room |
| `mold` | the humidity invites mold |
| `action`, `headline`, `detail` | the advice for the window |

Events `luftwaechter_level_changed` and `luftwaechter_reminder`.

## Hot tub: `guardian: spawaechter`
The **attention** binary sensor of each tub.

| Attribute | Meaning |
|---|---|
| `tub`, `tub_name` | id and name of the tub |
| `reasons` | the warnings: `no_power`, `silent`, `missed`, `cold`, `fault`, `offline` |
| `level` | good, fair or poor |
| `fault` | the fault the tub reported, or nothing |
| `water` | the last water temperature that was measured |
| `empty` | the tub is drained and is not watched |

## Electricity: `guardian: stromwaechter`
The **attention** binary sensor of the house.

| Attribute | Meaning |
|---|---|
| `reasons` | the warnings: `battery`, `floor`, `no_solar`, `solar_part`, `night`, `device`, `device_more`, `device_silent`, `silent` |
| `level` | good, fair or poor, or unknown while nothing is linked |
| `messages` | the warnings as sentences |

Event `stromwaechter_warning`.
