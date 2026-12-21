# Developing the equipment module for Turt's Minecraft But Fun

[Back to Turt's Minecraft But Fun](../README.md) · [Equipment architecture](ARCHITECTURE.md)

This repository contains the source for the equipment module and the Windows installer. The Gradle builds below
produce the equipment jar only. To play the full bundle, get the installer or the three matching jars from the
[latest release](https://github.com/Turtdle/turts-minecraft-but-fun/releases/latest).

The equipment mod ID is `turtsarmory`. The Java package (`com.modernarmory`), asset paths and jar filenames
still use the original name. The installer migrates `modern-armory-<version>` to `turts-minecraft-but-fun-<version>`
when the new folder does not already exist. It keeps the player's saves, settings and additional mods.

## Repository layout

| Path | What |
|------|------|
| `/` (root) | Main build for **Minecraft 1.21.1**: NeoForge 21.1.x, GeckoLib 4, Java 21. |
| `versions/26.3/` | Port for **Minecraft 26.3**: NeoForge 26.3.0.x, GeckoLib 5 (from Modrinth's maven), Java 25. A standalone Gradle build with its own wrapper and `settings.gradle`. |
| `src/main/resources/` | **Shared resources** (lang, GeckoLib geo models, textures, animations, item models, sounds, damage types, tags). The 26.3 build adds this folder as a resources source dir, so assets generated or tuned once work in both versions. |
| `versions/26.3/src/main/resources/` | Files that must differ in 26.x: recipes (26.x ingredient format). An `assets/<ns>/items/<item>.json` here overrides the generated item definition. |
| `versions/26.3/src/main/lang-overlay/` | 26.3-only lang keys, merged into the shared lang files (e.g. the key-binding category). |
| [`tools/installer/`](../tools/installer/) | Windows installer for the complete release. Run `tools\installer\build.bat` on Windows to build it. |
| `tools/recipe_unlocks.py` | Run `python tools/recipe_unlocks.py` after changing recipes to regenerate recipe book advancements for both versions. |
| `tools/modelgen/` | Python generator for the gun models (geo JSON, texture, placeholder animation, item display model). |

What the 26.3 build does with the shared root resources (task `prepareSharedAssets` in `versions/26.3/build.gradle`,
output in `versions/26.3/build/generated/sources/sharedAssets`):

* `assets/*/models/item/<item>.json`: GeckoLib items (`"parent": "builtin/entity"`, which no longer exists) are
  rewritten without that parent plus a particle texture, **keeping the display transforms**, so tuning the root
  model also tunes 26.3. Every item model also gets a 26.x item definition `items/<item>.json`
  (`minecraft:special` + `geckolib:geckolib` for GeckoLib items, `minecraft:model` otherwise).
* `assets/*/geo/**` and `assets/*/animations/**` are copied into GeckoLib 5's layout
  (`assets/*/geckolib/models/**`, `assets/*/geckolib/animations/**`). Animation files with no animations (the
  modelgen placeholder) are skipped, because GeckoLib 5 rejects them.
* `assets/*/lang/*.json` are merged with `versions/26.3/src/main/lang-overlay/<ns>/*.json`.
* `data/*/recipe/**` from the root is **not** used (1.21.1 ingredient format); 26.3 has its own copies. Both sets
  are written by `python tools/datagen/recipes.py` from one table.
* Java code is **not** shared: `versions/26.3/src/main/java` is a separate port (Minecraft 26.x and GeckoLib 5
  changed many APIs). Changes to the root code (including tuned constants such as `ClientState.ads*`) have to be
  ported by hand.

## Generating models

```
python tools/modelgen/build.py        # build every gun in tools/modelgen/guns/
python tools/modelgen/build.py m4     # build just one
```

Output goes to the shared `src/main/resources/assets/modernarmory/`, so both versions pick it up.

Other generated data (each script is the single source of its files):

```
python tools/modelgen/display.py        # models/item/<gun>.json display transforms (view classes)
python tools/modelgen/icons.py [id ...] # attachment inventory icons
python tools/texgen/make_textures.py    # scope textures, ammo icons
python tools/soundgen/make_sounds.py    # all sounds (gun_sounds.py: calibre reports, per-gun reload / cycle / draw sounds, sounds.json)
python tools/datagen/recipes.py         # every recipe, in BOTH formats (1.21.1 root + versions/26.3)
python tools/datagen/gunsmithing.py     # Gunsmith Table blueprints for every gun and attachment, from the models
```

## Building and running

Gradle itself runs on JDK 21 for both builds. The 26.3 build also needs JDK 25 to compile (as a Gradle
toolchain). To use JDKs you already have, point Gradle at both in `~/.gradle/gradle.properties`:

```
org.gradle.java.home=<path to JDK 21>
org.gradle.java.installations.paths=<path to JDK 21>,<path to JDK 25>
```

(Without that, the foojay toolchain resolver in `settings.gradle` downloads a matching JDK automatically.)

```
# 1.21.1
./gradlew build            # -> build/libs/modernarmory-<version>.jar
./gradlew runClient        # game dir: run/
./gradlew runAutotest      # scripted in-game test -> runs/autotest/screenshots/autotest_*.png
./gradlew runAutotest -Pscenario=tour -Pguns=m4,m2010   # per-gun tour -> autotest_tour_<gun>_*.png

# 26.3
cd versions/26.3
./gradlew build            # -> versions/26.3/build/libs/modernarmory-<version>.jar
./gradlew runClient        # game dir: versions/26.3/run/
./gradlew runAutotest      # same script -> versions/26.3/runs/autotest/screenshots/autotest_*.png
```

## Gun inspection

Press **Y** with a gun drawn. Rebind **Inspect gun** in Controls. Aiming, firing, reloading,
switching fire mode, opening a screen or putting the gun away ends the gesture. Pressing the
key during a draw or reload does nothing.

Run `./gradlew runAutotest -Pscenario=inspect` from each port. The full catalog run records
both sides of each gun and a frame per tick for one example of each movement. For a shorter
capture, add `-Pguns=ak47,anaconda,awm`. Lists of up to eight guns record every frame.
Check the final `[inspect]` result, including input priority, ammo, a left-handed hold, switching
slots and a simulated observer joining midway. Inspect the 20 Hz `autotest_inspect_*` frames
under `runs/autotest/screenshots/`. The `side` sequence shows the avatar.

Keep normal first-person arm length, reach and weapon scale. A large gun can extend beyond the
screen. Keep the grip and inspected detail clear as it turns and the support hand moves.

## Third-person reloads

Run `./gradlew runAutotest -Pscenario=reload_pose` in each port to exercise the gun catalog.
For a short preview use `-Pguns=m4,m590,anaconda,m249`. Lists of up to six guns save a frame
per tick in `runs/autotest/screenshots/autotest_reload_pose_<id>_NNN.png` at 20 ticks per second.
The full run captures six examples and saves one mid-reload frame for each remaining gun.

Look for the final `[reload_pose]` check count and any `Using standard item animation`
warnings. The checks cover progress, feed steps, reload completion, cancellation and
left-handed use. The late-tracking check sends the current step through its sync handler
to a simulated remote player. Review the frames for hand contact and the return to aiming.

## Multiplayer test

`./gradlew runServer` starts a dedicated server in `run/` (in `versions/26.3/run/` for 26.3). For the scripted
multiplayer test it needs, once: `eula.txt` with `eula=true` (accepting the Minecraft EULA), and a `server.properties`
with `online-mode=false` and `server-port=25599`, plus `ops.json` opping the offline test player `Dev`
(UUID `380df991-f603-344c-a090-369bad2a924a`). Then, while it runs, `./gradlew runAutotestMp` joins it and checks hits,
mastery sync, reloads, grenades, flashbangs, armour and the gun limit over the network (`[autotest] mp: 12 of 12`).

Known multiplayer gaps (cosmetic): other players don't see your muzzle flash; bolt / pump cycle sounds reach other
players at the moment of the shot rather than after it; a bullet that enters your view mid-flight restarts its tracer
burnout; ricochet paths differ slightly between clients; a drone pilot's idle body turns its head with the camera; a
frag grenade's 250 fragments are 250 network entities.

Code layout, how to add a gun / cartridge / attachment / sound set / view class, and where the
mod-wide tuning knobs live: [docs/ARCHITECTURE.md](ARCHITECTURE.md).

## Resources

Community documentation: https://docs.neoforged.net/ ·
GeckoLib wiki: https://wiki.geckolib.com/ ·
NeoForged Discord: https://discord.neoforged.net/

The Mojang mappings and their license are described at https://github.com/NeoForged/NeoForm/blob/main/Mojang.md
