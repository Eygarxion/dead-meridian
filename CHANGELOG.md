# Changelog

## 1.2.1

- Works with Blood and Gore (B.A.G). Zombies and husks killed with both mods installed stayed standing; now they fall. Wounded zombies keep this mod's way of moving and show their wounds, only their knees and elbows stay straight. With a random zombie texture pack (ETF) a zombie keeps the same face from the moment it spawns until its corpse is gone. Finishers play the way they do without B.A.G, also on wounded zombies, and the body is left to B.A.G as soon as the finisher is over. The B.A.G kill cam no longer starts during a finisher, and pressing a key in its first second no longer makes the screen jump there and back. Blood on a zombie sits on its body instead of floating around it. Turned, Runners, Crawlers, Prowlers, Swollen and Spitters smell blood and eat bodies like normal zombies do. Without B.A.G nothing changes. Thanks to greg_727 for the report.
- Zombies and husks that die falling backwards go down properly. Their legs folded under the body and spun around on the way.
- With TaCZ and Better Combat, a gun hanging on your back no longer shows up crooked in front of you when you swing a melee weapon in first person.
- The feet of a zombie knocked off the ground no longer jump to another spot.
- More zombies by day: about 2 around you on the first day instead of 1, and up to 9 from day 40 on instead of 3. Nights stay as they were and are still worse. If you have played before, your `deadmeridian-population.toml` keeps the old numbers. Set `day_per_player` to 6 and `day_chance` to 0.3, or delete the file to get a new one.

## 1.2.0

**Small cities**
- The gaps between the big places fill up: small cities with streets, shops, apartment blocks and offices. There is no boss in them, but there are zombies, and the buildings are furnished and worth searching from the ground floor to the roof.
- Five kinds, put together from 62 different lots. Brick towns with fire escapes, estates of tall apartment blocks, desert towns, snowed-in mountain towns and one that was bombed flat. Each only grows where it belongs, so you won't find palms in the snow.
- Moss, vines and a few trees have started on them, depending on the climate.

**The Bulwark's city**
- It is the oldest city on the map now, and nature has it. Trees push through the streets and roofs, vines hang from the overpass, and there are ponds where the road gave way.
- One skyscraper has fallen against its neighbor and stays there. Go in at the bottom and climb out at the top: the floors lean, and now and then the whole building groans and sways.
- Four new landmarks: a shopping mall, an Art Deco tower you can climb up to its copper crown, a glass tower with gardens and a waterfall, and a library with a tree through its dome.
- A metro station, flooded craters and army checkpoints in the streets, and new fronts for all the older towers.

**At sea**
- The cargo ship, the oil platform, the fishing boat, the speedboat, the sailboat and the life raft have been rebuilt.
- Boats float at their waterline. Some used to sit far too deep.
- New: a lighthouse, a car ferry, a patrol boat, a camp on rafts, drifting containers and buoys.

**Everywhere else**
- The upper cars in the scrapyard hung in the air. They stand on steel racks now.
- The other places keep their layout and theme and got better roofs, windows, facades and yards. The boss halls, the reactor, the black site, the shelters and the A-frame houses got the most.

**Hiding from the dead**
- Camouflage set, from leaves, leather and torn cloth: zombies see you from a little over half as far. They hear you just as well as before.
- Zombie camouflage set, from rotten flesh, bones and torn cloth: they take you for one of their own and walk right past you. Attack one of them or make too much noise and they see through it for 30 seconds. Bosses and raids aren't fooled.
- Every noise has a level from 1 to 5 now, and level 3 or more gives the zombie camouflage away. Walking, whispering and placing blocks are 1. Sprinting, breaking blocks, melee and suppressed shots are 2. Talking in voice chat, generators and a beeping pipe bomb are 3, motorcycles 4, gunshots, turrets and explosions 5. All of it can be changed in `deadmeridian-noise.toml`.
- Police and firefighter gear can be made at a crafting table. Until now you could only find it.
- Corpses drop bones too.

**Getting there**
- Treetops, snow and stone slabs don't hang in the air above a place anymore. Some biome mods plant their trees before the buildings go up, and the buildings took the trunks and left the tops. Now nothing grows where a building is going to stand, or so close to it that half the tree would be cut off.
- The game no longer freezes for seconds when you arrive at a big place. Zombies, bosses and animals wait for the land they are going to stand on. They used to make everything else wait for it.

**Skill tree**
- Every skill has a new icon that shows what it does, drawn in the style of the game.

**Good to know**
- Worlds and settings from 1.1 are kept. New and rebuilt places only appear in chunks nobody has been to yet.
- The server and everyone on it need the same version.

## 1.1.1

**Performance**
- Flickering lamps no longer cost you frames. Almost every building has them, a city has close to three hundred, and each one switched on its own around the clock. Every switch made the game light and draw the walls around it again, for you and for everyone on the server. Now the lamps of a room fail together, only near players, and the rest just stay on.
- With Sodium installed, drawing our mobs, vehicles and outfits takes a third less time, which you notice in a horde. They look exactly the same.

**Armor without the busywork**
- Two materials are left: kevlar fabric and ballistic plates. Sulfuric acid, aramid polymer and kevlar fiber are gone. A set of military armor took 81 crafts, now it takes 12.
- Two kevlar fabrics: 8 string, 4 coal and 2 redstone. Two ballistic plates: 8 iron ingots and 6 bricks.
- The three military outfits, the hazmat suit and the armor upgrades are made of these two plus leather, dye or glass. The Juggernaut wants more of both than before.
- The Military Workbench takes orders. Set x1, x5, x10 or All next to the craft button, and it carries on until it is done or the materials on it run out.
- Leftovers aren't lost: aramid polymer turns into kevlar fabric, kevlar fiber into string and sulfuric acid into gunpowder. Chests hold fabric, plates and gunpowder where those used to be.

**Good to know**
- Worlds and settings from 1.1.0 are kept. The server and everyone on it need the same version.

## 1.1.0

**The special zombies, from scratch**
- New models and textures for all 15: the Abomination, Bulwark, Meltdown, Drifter, Runaway, Brood Mother, Subject Zero, Prowler, Screamer, Runner, Blind, Crawler, Spitter, Snare and Swollen.
- New animations for everything they do. Feet stay where they are put down, bodies lean into turns and stairs, and loose parts swing along. Every ability, blow, hit and death has its own.
- A boss takes two and a half seconds to go down instead of one.

**People, places and machines**
- New skins for all bandits and survivors: drawn pixel by pixel, with coats, hoods and hair on a second layer. Their models are the same.
- The hatchery fits the new Brood Mother: eggs, flesh, ground, trees and the growth on the glass.
- New models for the seven outfits, the motorcycle, the gyrocopter, the Scrap Huey and both turrets. You can look through the windows of the aircraft, from outside and from the cockpit.
- All 18 corpses have been redone, in the same poses and places.
- Plain zombies and husks bend their knees and elbows too, and there are five ways they drag themselves along. A resource pack that brings its own zombie still goes first, and `moving_bodies` in `deadmeridian-effects-client.toml` turns it off.
- Players who have turned bend their knees and elbows. Now and then they look at their own hand as if they should know it, and they go down on their knees before they fall.
- Devices on your chest sit on top of the outfit, not inside a pouch.

**Finishers**
- The same 20 finishers, animated from scratch. Elbows, knees and waists bend, hands hold on to what they grab, and the blade lands where the blood is.
- What you finish off really falls. It crumples, slides down the wall behind it and lies on the stairs it fell on. It used to tip over like a board, hang above the ground or sink into it.
- In first person you see your own arms and weapon do the work. In third person the camera finds a free view of the two of you, in a corridor or in the middle of a horde too.
- You step into place on your own, and the finisher turns to where there is room for it. It works the same with outfits, armor, shields, elytra and any melee weapon.
- The Swollen's blast after its finisher no longer hurts you or throws you back.
- The finisher prompt hardly ever showed up: the game didn't count the damage of your weapon, so a zombie had to be down to its last half heart. It shows as soon as one hit would kill it now, the way it was meant to.

**Title screen**
- Same street, same scene, filmed again. The lookout wears the night outfit of the game and has a lot more to do: he leans out, watches the Bulwark, pulls back and signals to you.
- The Bulwark is the new one. The street is wet, and the flickering lamp shows in it.
- He is on the mod's icon now, too.

**Fixed**
- The Prowler's leap never looked right because the game kept turning it back towards its old path: it slid along while crouching and flew sideways or backwards. It faces you now, crouches on the spot and comes straight at you. The Runaway and the Snare had the same problem.
- Zombies that stood still and attacked could be turned up to 75 degrees away from what they were hitting.
- The Snare turns with whoever it is pulling in.
- With a TaCZ gun in your hands, the interact hint showed on every one of our blocks. It only shows on those that do something now, and you can get on the vehicles without putting the gun away.
- With the voice volume at zero, the text of the radio on the title screen was gone before you could read it.
- The quest "Old World Stubbornness" couldn't be finished: a netherite pickaxe needs an upgrade template from the closed Nether. The Military Workbench makes one from a diamond pickaxe, two netherite ingots and a block of iron.

**Good to know**
- Worlds and settings from 1.0.2 are kept. The server and everyone on it need the same version.
- Resource packs that change the old zombie textures don't fit the new models.

## 1.0.2

**Screens**
- The starting gear screen fits every window size and GUI scale. The cards rearrange themselves, and the screen scrolls when there still isn't enough room. Long descriptions are no longer cut off.
- Military Workbench: materials take two rows when needed, amounts are below the icons, and long names are shown in full. The JEI page has room for recipes with 10 materials.
- Survivor screen: the buttons are in front of the panel, the one under the mouse is easy to see, and unavailable ones are darker.
- Professor screen: "Deliver DNA" fits its button.
- The potion swirls of your own bleeding and infection no longer cover your view in first person. Other players still see them, and so do you in third person.

**Fixed**
- The items of a player who died infected could be lost: in a safe zone, on Peaceful, or with `doMobLoot` off.
- The motorcycle, gyrocopter and Scrap Huey couldn't be crafted at all. Their recipes need more materials than the workbench has slots. What doesn't fit is taken from your inventory now.
- Zombies couldn't break wooden doors that were placed from the inside and waited in front of them forever.
- Killing the Abomination, Bulwark, Drifter or Meltdown didn't raise the threat level.
- Using your own ender chest, backpack, vehicle trunk, accessories, your partner's bag or a workbench in a safe zone counted as theft.
- Survivors restocked their daily trades when you left the world and came back.
- The tail and rotor of the helicopters, and the arms of the Brood Mother, disappeared when the body was out of view.
- A rescue from one world could carry over into the next one you opened.
- A Drifter saved while clinging to a wall hung in the air after loading.
- Smoke grenade clouds started over after loading.
- The turret ammo screen could be used from far away, or after the turret was broken.
- Molotovs thrown by zombies set blocks on fire with `mobGriefing` off.
- Some lines and the trap bait came right away instead of after a short delay.

**Good to know**
- The Nether and the End are closed in Dead Meridian and ocean monuments don't generate. Mods that add bosses there load fine, but you can't reach those bosses in normal play.
- PlayerRevive, Sophisticated Backpacks and JEI are now listed as optional mods. None of them is required.
- Worlds, items and settings from 1.0.1 are kept. If you go back to 1.0.1 while a workbench is building a vehicle, the materials are in a barrel in its output slot.
- For addon authors: the Java package is `com.eygarxion.deadmeridian` now. The mod id and all registry names are the same.

## 1.0.1

- Quest book included: with FTB Quests installed, the Dead Meridian quests (story, boss DNA hunt, challenges, first days, weapons, world, base and radiation chapters) install automatically on first launch. Existing quest books are never overwritten. TaCZ-specific quests appear only when TaCZ is installed.
- Weapon attachments sit in the main Dead Meridian creative tab, and the workbench category is called "Weapon Attachments".
- The separate "Building Blocks" creative tab is gone; its blocks are in the Decoration and Corpses tabs.
- Removed a leftover test command.
- The mod list links to the CurseForge page and the GitHub issue tracker.
- Internal cleanup: everything is one mod now, no leftover add-on names.

## 1.0.0

- Initial release.
