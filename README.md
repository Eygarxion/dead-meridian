# Dead Meridian

A zombie apocalypse mod for **Minecraft 1.21.1** on **NeoForge**.

The Meridian virus started as a secret bioweapon program. The test subjects escaped, the walls fell, and now the world belongs to the dead. Survive, scavenge abandoned cities, hunt down the seven subjects of Project Meridian, and bring their DNA to the one man who might still build a cure.

Download it on CurseForge: https://www.curseforge.com/minecraft/mc-mods/dead-meridian

What changed in each version: [CHANGELOG.md](CHANGELOG.md)

## Features
- Special zombies with their own models, sounds and behavior; they react to noise, light and blood, break doors and climb on each other
- 7 bosses, each in its own location
- Ruined cities, hospitals, prisons, military bases, research facilities, ships and oil rigs
- Zombie raids that can hit at any hour, infection, bleeding and radiation
- Survivors, bandits and soldiers with full English and Turkish voice acting
- A story built around the 7 bosses and the Professor
- Melee weapons, grenades, armor sets and a military workbench
- Drivable vehicles that run on fuel: a motorcycle, a gyrocopter and a scrap Huey helicopter
- Optional support for TaCZ, Better Combat, Simple Voice Chat, Pufferfish's Skills, FTB Quests, PlayerRevive, Sophisticated Backpacks and JEI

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
The mod is built without Gradle. `build.sh` compiles `src/` with `javac` against a classpath listed in `build/cp.txt` (Minecraft 1.21.1, NeoForge 21.1.x and the optional mods' jars), and packs `res/` into `build/deadmeridian-<version>.jar`. `tools/build/make_cp.sh` writes that classpath from a NeoForge installation.

`tools/` holds the Python scripts used to generate structures, textures, models, sounds and data. They are not part of the mod jar.

## Credits

Made with support from Claude (Anthropic).

## License
All Rights Reserved. See [LICENSE](LICENSE).
