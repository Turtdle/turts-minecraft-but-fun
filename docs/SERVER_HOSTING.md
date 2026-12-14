# Hosting Turt's Minecraft But Fun

Pick the same Minecraft Java Edition version for the server and every player. You can run a dedicated
server yourself or use a host that supports NeoForge and lets you upload custom jars.

| Minecraft | Server Java | NeoForge | GeckoLib |
| --- | --- | --- | --- |
| 1.21.1 | 21 | 21.1.267 | 4.9.3 |
| 26.3 | 25 | 26.3.0.113 | 5.5.7 |

## Set up the server

1. Select NeoForge for your version in the hosting panel. If you're hosting it yourself, use the
   [NeoForge installer](https://neoforged.net/) and choose **Install server**.
2. Start the server once to create its folders, then stop it. Review the Minecraft EULA and accept it if you agree.
3. Open the [latest release](https://github.com/Turtdle/turts-minecraft-but-fun/releases/latest) and download
   **all three jars** for your Minecraft version. The release's
   [install.json](https://github.com/Turtdle/turts-minecraft-but-fun/releases/latest/download/install.json)
   lists them under `mods` for each version.
4. Put one `turtsfun` jar, one `modernarmory` jar and one `geckolib-neoforge` jar in the server's `mods` folder.
   The Windows installer is for players.
5. Keep `online-mode=true` in `server.properties`. For a private server, set `white-list=true`, start the server
   and run `whitelist add <player>` in the server console for each friend.
6. Start the server if it isn't already running. Once the log says `Done`, share the address with your players.

Players should [install the same release](../README.md#start-playing), launch **Turt's Minecraft But Fun** for the
matching version and choose **Multiplayer → Add Server**. That profile includes both modules.

## If a player sees "Turt's Minecraft But Fun required"

Check that the player picked the server's Minecraft version in the launcher. If they did, compare the server's
three jars with the files from the release the players installed. Starting with r4, the server checks the
contents of those jars when players connect. Two releases can have identical filenames and different contents.
Unrelated client mods don't count toward this check.

If the server runs the latest release, the player can close the game and launcher and rerun the
[Windows installer](https://github.com/Turtdle/turts-minecraft-but-fun/releases/latest/download/TurtsMinecraftButFunInstaller.exe).
If the server runs an older release, use the matching jars from that release or update the server and players together.

## Update an existing world

1. Stop the server and back up the world, configuration and current jars.
2. Stay on the world's Minecraft version. Replace the three jars together, even if the filenames haven't changed.
   Leave unrelated mods in place. Check for duplicate copies of each jar.
3. Restart the server and check the log for errors. Have everyone rerun the installer or update their three jars
   before reconnecting.

King's Tombs generate in new Overworld chunks. Explore beyond the area you've already visited to find one.

> [!WARNING]
> Beacon rematches rebuild the Last Witness, Crystal Golem and Umbral Isle arenas. They erase player builds
> inside those arenas except for the activating base. Container contents drop as items. Keep shared storage
> and bases outside the arenas.
