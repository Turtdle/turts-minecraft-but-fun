"""Run the Windows installer in temporary launcher folders. Use a release folder and optionally --online to test GitHub Latest."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
EXE = "TurtsMinecraftButFunInstaller.exe"


def exercise(release, target, legacy, online=False):
    version = target["minecraft"]
    key = "turts-minecraft-but-fun-" + version
    old = "modern-armory-" + version
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        profiles = root / "launcher_profiles.json"
        current = root / "instances" / key
        before = root / "instances" / old
        state = {"profiles": {"vanilla": {"name": "Keep this"}}, "selectedProfile": "vanilla"}
        if legacy:
            state["profiles"][old] = {"name": "Old profile", "gameDir": str(before),
                                      "javaArgs": "-Xmx5G", "icon": "Chest"}
            state["selectedProfile"] = old
            (before / "saves" / "Test").mkdir(parents=True)
            (before / "saves" / "Test" / "level.dat").write_bytes(b"saved world")
            (before / "options.txt").write_bytes(b"settings")
            (before / "mods").mkdir()
            (before / "mods" / "other.jar").write_bytes(b"other")
            (before / "mods" / "turtsfun-old.jar").write_bytes(b"obsolete")
        profiles.write_text(json.dumps(state), encoding="utf-8", newline="\n")
        cmd = [str(release / EXE), "--minecraft-dir", tmp, "--version", version, "--yes", "--skip-neoforge"]
        if not online:
            cmd.extend(["--release-dir", str(release)])
        for attempt in range(1 if online else 2):
            subprocess.run(cmd, check=True, timeout=120)
            result = json.loads(profiles.read_bytes())
            assert set(result["profiles"]) == {"vanilla", key}
            assert result["profiles"]["vanilla"] == state["profiles"]["vanilla"]
            assert result["selectedProfile"] == (key if legacy else "vanilla")
            profile = result["profiles"][key]
            assert profile["name"] == f"Turt's Minecraft But Fun ({version})"
            assert profile["lastVersionId"] == "neoforge-" + target["neoforge"]
            assert Path(profile["gameDir"]) == current and not before.exists()
            if attempt == 0:
                assert json.loads(Path(str(profiles) + ".bak-" + key).read_bytes()) == state
            if legacy:
                assert profile["javaArgs"] == "-Xmx5G" and profile["icon"] == "Chest"
                assert (current / "options.txt").read_bytes() == b"settings"
                assert (current / "saves" / "Test" / "level.dat").read_bytes() == b"saved world"
                assert (current / "mods" / "other.jar").read_bytes() == b"other"
            mods = current / "mods"
            expected = set(target["mods"]) | ({"other.jar"} if legacy else set())
            assert {f.name for f in mods.glob("*.jar")} == expected
            for jar in target["mods"]:
                assert (mods / jar).read_bytes() == (release / jar).read_bytes()
        if not online:
            before.mkdir()
            saved = profiles.read_bytes()
            assert subprocess.run(cmd, timeout=60).returncode == 1
            assert profiles.read_bytes() == saved and before.exists() and current.exists()
        print(version, "upgrade" if legacy else "fresh", "online" if online else "local", "passed")


if __name__ == "__main__":
    assets = Path(sys.argv[1]).resolve()
    for entry in json.loads((assets / "install.json").read_bytes())["targets"]:
        if "--online" in sys.argv:
            exercise(assets, entry, True, online=True)
        else:
            exercise(assets, entry, False)
            exercise(assets, entry, True)
