# Dead Meridian

A zombie apocalypse mod for **Minecraft 1.21.1** on **NeoForge**.

![All 15 special zombies in a ruined city](docs/horde.webp)

The Meridian virus started as a secret bioweapon program. The test subjects escaped, the walls fell, and now the world belongs to the dead. Survive, scavenge abandoned cities, hunt down the seven subjects of Project Meridian, and bring their DNA to the one man who might still build a cure.

Download it on CurseForge: https://www.curseforge.com/minecraft/mc-mods/dead-meridian

What changed in each version: [CHANGELOG.md](CHANGELOG.md)

## Features
- 15 special zombies, each with its own model, sounds and behavior. They react to noise, light and blood, break doors and climb on each other
- 7 bosses, each in its own location
- A huge city that nature has taken back, small cities for every climate, hospitals, prisons, military bases, research facilities, lighthouses, ships and oil rigs
- Zombie raids that can hit at any hour, infection, bleeding and radiation
- Survivors, bandits and soldiers with full English and Turkish voice acting
- A story built around the 7 bosses and the Professor
- Melee weapons, grenades, armor sets and a military workbench
- Camouflage that nearly halves how far zombies see you, and a suit made of their own dead that lets you walk among them as long as you stay quiet
- 20 finishers for zombies that are one hit away from death (G by default)
- Drivable vehicles that run on fuel: a motorcycle, a gyrocopter and a scrap Huey helicopter
- Optional support for TaCZ, Better Combat, Simple Voice Chat, Pufferfish's Skills, FTB Quests, PlayerRevive, Sophisticated Backpacks and JEI

## Pictures
![The Bulwark's city, taken back by nature](docs/city.webp)

| | |
|---|---|
| ![Small city: brick town](docs/brick-town.webp) | ![Small city: apartment estate](docs/apartment-estate.webp) |
| ![Small city: desert town](docs/desert-town.webp) | ![Small city: mountain town](docs/mountain-town.webp) |
| ![Small city: bombed flat](docs/ruined-town.webp) | ![Zombie camouflage in use](docs/zombie-camouflage.webp) |
| ![Car ferry](docs/car-ferry.webp) | ![Cargo ship](docs/cargo-ship.webp) |
| ![Oil platform](docs/oil-platform.webp) | ![Lighthouse](docs/lighthouse.webp) |
| ![A camp on rafts](docs/raft-camp.webp) | ![A finisher on a Spitter](docs/finisher.webp) |
| ![Bulwark](docs/bulwark.webp) | ![Prowler](docs/prowler.webp) |
| ![Drifter](docs/drifter.webp) | ![Brood Mother](docs/brood-mother.webp) |
| ![Meltdown](docs/meltdown.webp) | |

## Requirements
- Minecraft 1.21.1
- NeoForge 21.1.x
- Java 21

No other mods are required.

## Compatibility
The Nether and the End are closed in this mod, and vanilla structures such as ocean monuments don't generate. Bosses of other mods that need them (an Ender Dragon, Wither or Elder Guardian rework, for example) load fine but can't be reached in normal play.

## World generation
When a new world is created, the mod looks for suitable places for the boss areas and the research facility within ±7,000 blocks of the world center (0, 0) on the X and Z axes, and for cities within ±8,000 blocks. These are search limits, not a guarantee that every structure generates in every world.

## Reporting bugs
Open an issue on this repository, or leave a comment on the CurseForge page. Please include your `logs/latest.log` and the list of mods you use.

## Building
There is no Gradle in this project. `classpath.sh` writes the jars of a NeoForge 21.1.x installation and of the optional mods into `build/cp.txt`. `build.sh` compiles `src/` against them and packs everything into `build/deadmeridian-<version>.jar`.

```
LIBS=<NeoForge>/libraries MODS=<optional mods> ./classpath.sh
./build.sh
```

## Credits
Made with support from AI.

## License
All Rights Reserved. See [LICENSE](LICENSE).
