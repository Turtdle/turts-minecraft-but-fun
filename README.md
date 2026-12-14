# Turt's Minecraft But Fun

Ride a Wishing Star to the floating islands of **Starlight**. Watch the sand for signs of the Moon Serpent,
or cross the lake on Starwater Isle and face the Starlight Leviathan. Play solo or with friends on
Minecraft Java Edition **1.21.1** or **26.3** with NeoForge.

**[Download the Windows installer](https://github.com/Turtdle/turts-minecraft-but-fun/releases/latest/download/TurtsMinecraftButFunInstaller.exe)** · [Release notes](https://github.com/Turtdle/turts-minecraft-but-fun/releases/latest) · [Host a server](docs/SERVER_HOSTING.md)

![A galaxy of purple and blue stars swirls above Umbral Isle under the full moon in Starlight](docs/umbral-isle.png)

## Start playing

1. Open Minecraft Java Edition once, then close both the game and the launcher.
2. Run `TurtsMinecraftButFunInstaller.exe`, choose your Minecraft version and click **Install**.
3. Reopen the launcher and select **Turt's Minecraft But Fun (1.21.1)** or **Turt's Minecraft But Fun (26.3)**.

**Back up your world before updating.** Download the current installer to rename an older profile and keep its worlds and settings.
The installer sets up NeoForge, both Minecraft But Fun modules and GeckoLib in a separate folder for each version.
Everyone on a server needs the same release, even when the jar names stay the same.

## Your first adventure

- **Open the Book of Monsters** in your inventory for clues about where to find each creature.
- **Try a dodge roll.** Sprinting is automatic. Tap **Left Ctrl** to roll in the direction you're moving, or stand still to roll backward. Chain three hits with a sword or axe.
- **Look for the King's Tomb** underground in the Overworld. The Lost Raider guards the Shards of Narsil you'll need to reforge Andúril. In an existing world, explore new chunks to find a tomb.
- **Head to Starlight.** Surround a netherite ingot with eight Starlight Fragments to craft a Wishing Star. It seats four. Once you land, follow the Star Gates to the other islands.

> [!WARNING]
> **Keep builds outside the Last Witness, Crystal Golem and Umbral Isle arenas.** Placing a beacon on the
> center of a 3×3 base of Blocks of Starlight at a defeated boss's site starts a rematch. These three arenas
> rebuild and erase player builds except for the activating base. Container contents drop as items.

## Manual install

Install [NeoForge](https://neoforged.net/) for your Minecraft version. From the
[latest release](https://github.com/Turtdle/turts-minecraft-but-fun/releases/latest), put all three jars for
that version in your game's `mods` folder. Replace older copies of `turtsfun`, `modernarmory` and `geckolib-neoforge`.

| Minecraft Java Edition | NeoForge | GeckoLib |
| --- | --- | --- |
| 1.21.1 | 21.1.267 | 4.9.3 |
| 26.3 | 26.3.0.113 | 5.5.7 |

The release's [install.json](https://github.com/Turtdle/turts-minecraft-but-fun/releases/latest/download/install.json)
lists the exact jar filenames for each version. For multiplayer, follow the [server setup guide](docs/SERVER_HOSTING.md).

## Source code

This repository contains [the equipment module](docs/DEVELOPMENT.md) and the [Windows installer](tools/installer/).
The [release downloads](https://github.com/Turtdle/turts-minecraft-but-fun/releases/latest) include the compiled
Turt's Minecraft But Fun mod for both versions.
