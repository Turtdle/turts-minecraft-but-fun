// Turt's Minecraft But Fun installer: a small Windows exe (C#, .NET Framework 4.x, which ships with Windows 10/11, so players
// need nothing else). Build: tools/installer/build.bat (uses the C# compiler that comes with Windows).
//
// Lunar Client: --lunar-pack <destination.mrpack> exports a self-contained NeoForge pack for the Modpacks tab.
// No local launcher files are needed or changed for that path.
//
// Minecraft Launcher:
//  1. Finds Minecraft Java Edition (%APPDATA%\.minecraft with the launcher's launcher_profiles.json). If it isn't
//     there, it says so and changes nothing.
//  2. Reads install.json from the latest release of the mod's GitHub repository: per Minecraft version, the NeoForge
//     version and the jars to put in the mods folder (both Minecraft But Fun modules and GeckoLib). So a new
//     mod version needs a new release, not a new installer.
//  3. Installs NeoForge for that Minecraft version (unless it already is), running NeoForge's own installer with the
//     Java runtime the Minecraft Launcher brings along.
//  4. Puts the mods and GeckoLib into their own game folder (.minecraft\instances\turts-minecraft-but-fun-<version>\mods),
//     replacing older copies there (OwnedPrefixes) and leaving any other mods alone.
//  5. Adds a "Turt's Minecraft But Fun (<version>)" profile to the Minecraft Launcher (keeping a backup of the profiles file).
//
// Options (mostly for testing): --version <mc>  --minecraft-dir <dir>  --release-dir <local folder with install.json
// and the jars, instead of GitHub>  --java <java.exe>  --skip-neoforge  --yes (no window: install and exit).

using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Net;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;

[assembly: System.Reflection.AssemblyTitle("Turt's Minecraft But Fun Installer")]
[assembly: System.Reflection.AssemblyProduct("Turt's Minecraft But Fun")]
[assembly: System.Reflection.AssemblyVersion("1.2.0.0")]

namespace TurtsMinecraftButFun.Installer
{
    /// <summary>What to install for one Minecraft version (one entry of install.json).</summary>
    sealed class Target
    {
        public string Minecraft;      // e.g. "1.21.1"
        public string NeoForge;       // e.g. "21.1.267"
        public List<string> Mods = new List<string>(); // jar file names in the release
        public string Label { get { return "Minecraft " + Minecraft + " (NeoForge " + NeoForge + ")"; } }
        public string VersionId { get { return "neoforge-" + NeoForge; } }
        public string ProfileKey { get { return "turts-minecraft-but-fun-" + Minecraft; } }
        public string LegacyKey { get { return "modern-armory-" + Minecraft; } }
        public string ProfileName { get { return "Turt's Minecraft But Fun (" + Minecraft + ")"; } }
    }

    static class Program
    {
        /// <summary>The GitHub repository the mod is released from ("owner/name").</summary>
        internal const string Repo = "Turtdle/turts-minecraft-but-fun";
        internal const string NeoForgeMaven = "https://maven.neoforged.net/releases/net/neoforged/neoforge/";
        /// <summary>Jar name prefixes the installer owns in its mods folder: older copies of these are replaced.</summary>
        // jar names of the mods this installer manages: older versions of these are removed (modernarmory = equipment,
        // turtsfun = Turt's Minecraft But Fun)
        internal static readonly string[] OwnedPrefixes = { "modernarmory", "turtsfun", "geckolib" };

        [STAThread]
        static int Main(string[] args)
        {
            ServicePointManager.SecurityProtocol = (SecurityProtocolType)3072 | (SecurityProtocolType)12288; // TLS 1.2 + 1.3
            var opts = Options.Parse(args);
            if (opts.Headless)
            {
                var log = new Action<string>(Console.WriteLine);
                try { return new Installer(opts, log).Run(opts.Version) ? 0 : 1; }
                catch (Exception e) { log("Failed: " + e.Message); return 1; }
            }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainForm(opts));
            return 0;
        }
    }

    sealed class Options
    {
        public string Version, MinecraftDir, ReleaseDir, Java, LunarPack;
        public bool SkipNeoForge, Headless, ProfileOnly;

        public static Options Parse(string[] a)
        {
            var o = new Options();
            for (int i = 0; i < a.Length; i++)
            {
                switch (a[i])
                {
                    case "--lunar-pack": o.LunarPack = a[++i]; break;
                    case "--version": o.Version = a[++i]; break;
                    case "--minecraft-dir": o.MinecraftDir = a[++i]; break;
                    case "--release-dir": o.ReleaseDir = a[++i]; break;
                    case "--java": o.Java = a[++i]; break;
                    case "--skip-neoforge": o.SkipNeoForge = true; break;
                    case "--profile-only": o.ProfileOnly = true; break;
                    case "--yes": o.Headless = true; break;
                }
            }
            if (o.MinecraftDir == null)
                o.MinecraftDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), ".minecraft");
            return o;
        }
    }

    sealed class Installer
    {
        readonly Options opts;
        readonly Action<string> log;
        string releaseJsonCache;

        public Installer(Options opts, Action<string> log)
        {
            this.opts = opts;
            this.log = log;
        }

        string ProfilesFile { get { return Path.Combine(opts.MinecraftDir, "launcher_profiles.json"); } }

        /// <summary>Whether Minecraft Java Edition is installed (the launcher has made its folder and profiles file).</summary>
        public bool MinecraftInstalled()
        {
            return Directory.Exists(opts.MinecraftDir) && File.Exists(ProfilesFile);
        }

        /// <summary>A running Minecraft Launcher would overwrite the profile we add.</summary>
        public static bool LauncherRunning()
        {
            foreach (var name in new[] { "MinecraftLauncher", "Minecraft" })
                if (Process.GetProcessesByName(name).Length > 0) return true;
            return false;
        }

        // ---- install.json ---------------------------------------------------------------------------------

        public List<Target> Targets()
        {
            string json = opts.ReleaseDir != null ? File.ReadAllText(Path.Combine(opts.ReleaseDir, "install.json"))
                                                  : DownloadString(AssetUrl("install.json"));
            var root = (Dictionary<string, object>)new JavaScriptSerializer().DeserializeObject(json);
            var list = new List<Target>();
            foreach (var t in (object[])root["targets"])
            {
                var d = (Dictionary<string, object>)t;
                var target = new Target { Minecraft = (string)d["minecraft"], NeoForge = (string)d["neoforge"] };
                foreach (string name in (object[])d["mods"])
                {
                    if (name != Path.GetFileName(name) || !name.EndsWith(".jar", StringComparison.OrdinalIgnoreCase))
                        throw new InvalidDataException("Invalid jar name in install.json.");
                    target.Mods.Add(name);
                }
                list.Add(target);
            }
            return list;
        }

        string LatestRelease()
        {
            if (releaseJsonCache == null)
                releaseJsonCache = DownloadString("https://api.github.com/repos/" + Program.Repo + "/releases/latest");
            return releaseJsonCache;
        }

        string AssetUrl(string fileName)
        {
            var release = (Dictionary<string, object>)new JavaScriptSerializer().DeserializeObject(LatestRelease());
            foreach (var a in (object[])release["assets"])
            {
                var asset = (Dictionary<string, object>)a;
                if ((string)asset["name"] == fileName) return (string)asset["browser_download_url"];
            }
            throw new Exception(fileName + " is missing from the latest Minecraft But Fun release");
        }

        // ---- the install ----------------------------------------------------------------------------------

        public bool Run(string minecraftVersion)
        {
            if (opts.LunarPack == null && !MinecraftInstalled())
            {
                log("Minecraft Java Edition isn't installed here (" + opts.MinecraftDir + "). Nothing was changed.");
                return false;
            }
            var targets = Targets();
            var target = minecraftVersion == null ? targets[0] : targets.FirstOrDefault(t => t.Minecraft == minecraftVersion);
            if (target == null) throw new Exception("No Turt's Minecraft But Fun release for Minecraft " + minecraftVersion);

            if (!Regex.IsMatch(target.Minecraft, @"^[0-9]+(\.[0-9]+)+$"))
                throw new InvalidDataException("Invalid Minecraft version in install.json.");
            if (opts.LunarPack != null)
            {
                if (opts.ProfileOnly) throw new ArgumentException("Choose either a launcher profile or a Lunar pack.");
                ExportLunar(target);
                return true;
            }
            log("Installing Turt's Minecraft But Fun for " + target.Label);
            string instances = Path.Combine(opts.MinecraftDir, "instances");
            string current = Path.Combine(instances, target.ProfileKey);
            string legacy = Path.Combine(instances, target.LegacyKey);
            if (Directory.Exists(current) && Directory.Exists(legacy))
                throw new IOException("Two instance folders exist for " + target.Label +
                    ". Back them up and move the unused folder outside instances before updating.");
            string gameDir = Directory.Exists(legacy) ? legacy : current;
            string mods = Path.Combine(gameDir, "mods");
            if (opts.ProfileOnly)
            {
                // Local release tooling has already installed and verified the jars.
                if (target.Mods.Count == 0 || !target.Mods.All(jar => File.Exists(Path.Combine(mods, jar))))
                    throw new IOException("Missing installed files for " + target.ProfileName);
                AddProfile(target, gameDir, current);
                return true;
            }
            if (!opts.SkipNeoForge) InstallNeoForge(target);

            Directory.CreateDirectory(mods);
            // Finish downloading the entire set before touching the existing installation.
            string staging = Path.Combine(gameDir, ".install-" + Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(staging);
            try
            {
                StageJars(target, staging);

                var managed = Directory.GetFiles(mods, "*.jar").Where(path => Program.OwnedPrefixes.Any(prefix =>
                    Path.GetFileName(path).StartsWith(prefix + "-", StringComparison.OrdinalIgnoreCase))).ToList();
                foreach (var old in managed)
                {
                    try { using (File.Open(old, FileMode.Open, FileAccess.ReadWrite, FileShare.None)) { } }
                    catch (IOException e) { throw new IOException("Close Minecraft " + target.Minecraft + " before updating.", e); }
                }
                foreach (var jar in target.Mods)
                {
                    string dest = Path.Combine(mods, jar);
                    string source = Path.Combine(staging, jar);
                    if (File.Exists(dest)) File.Replace(source, dest, null);
                    else File.Move(source, dest);
                    log("Installed " + (jar.StartsWith("geckolib-") ? "GeckoLib" :
                        jar.StartsWith("turtsfun-") ? "Turt's Minecraft But Fun" : "equipment module") + ".");
                }
                foreach (var old in managed)
                {
                    if (target.Mods.Contains(Path.GetFileName(old), StringComparer.OrdinalIgnoreCase)) continue;
                    File.Delete(old);
                    log("Removed an older module version.");
                }
            }
            finally
            {
                foreach (var file in Directory.GetFiles(staging)) File.Delete(file);
                Directory.Delete(staging);
            }

            AddProfile(target, gameDir, current);
            log("Done. Open the Minecraft Launcher, choose \"" + target.ProfileName + "\" next to the Play button, and press Play.");
            return true;
        }

        void StageJars(Target target, string staging)
        {
            if (target.Mods.Count == 0 || target.Mods.Distinct(StringComparer.OrdinalIgnoreCase).Count() != target.Mods.Count)
                throw new InvalidDataException("Empty or duplicate mod list in install.json.");
            foreach (var jar in target.Mods)
            {
                string dest = Path.Combine(staging, jar);
                if (opts.ReleaseDir != null) File.Copy(Path.Combine(opts.ReleaseDir, jar), dest);
                else DownloadFile(AssetUrl(jar), dest);
            }
        }

        // Modrinth format v1. Bundle the release jars under overrides so importing never resolves
        // a different version of the mods, even if a newer GitHub release has since shipped.
        void ExportLunar(Target target)
        {
            string dest = Path.GetFullPath(opts.LunarPack);
            if (!String.Equals(Path.GetExtension(dest), ".mrpack", StringComparison.OrdinalIgnoreCase))
                throw new ArgumentException("Choose a .mrpack file for Lunar Client.");
            string staging = Path.Combine(Path.GetDirectoryName(dest), ".lunar-" + Guid.NewGuid().ToString("N"));
            string pack = Path.Combine(staging, "export.mrpack");
            string version = opts.ReleaseDir == null
                ? (string)((Dictionary<string, object>)new JavaScriptSerializer().DeserializeObject(LatestRelease()))["tag_name"]
                : "local";
            var index = new {
                formatVersion = 1, game = "minecraft", name = target.ProfileName,
                versionId = version + "-" + target.Minecraft, files = new object[0],
                dependencies = new { minecraft = target.Minecraft, neoforge = target.NeoForge }
            };
            log("Creating Lunar Client pack for " + target.Label + "...");
            Directory.CreateDirectory(staging);
            try
            {
                StageJars(target, staging);
                using (var stream = new FileStream(pack, FileMode.CreateNew, FileAccess.Write))
                using (var zip = new ZipArchive(stream, ZipArchiveMode.Create))
                {
                    using (var writer = new StreamWriter(zip.CreateEntry("modrinth.index.json").Open(), new UTF8Encoding(false)))
                        writer.Write(new JavaScriptSerializer().Serialize(index));
                    foreach (var jar in target.Mods)
                    {
                        string path = Path.Combine(staging, jar);
                        using (var source = File.OpenRead(path))
                        using (var check = new ZipArchive(source, ZipArchiveMode.Read, true))
                        {
                            if (check.Entries.Count == 0) throw new InvalidDataException("Empty jar: " + jar);
                            source.Position = 0;
                            using (var output = zip.CreateEntry("overrides/mods/" + jar, CompressionLevel.NoCompression).Open())
                                source.CopyTo(output);
                        }
                    }
                }
                if (File.Exists(dest)) File.Replace(pack, dest, null);
                else File.Move(pack, dest);
            }
            finally
            {
                foreach (var file in Directory.GetFiles(staging)) File.Delete(file);
                Directory.Delete(staging);
            }
            log("Saved " + dest);
            log("Drag the .mrpack file into Lunar Client's Modpacks tab.");
        }

        void InstallNeoForge(Target target)
        {
            string versionJson = Path.Combine(opts.MinecraftDir, "versions", target.VersionId, target.VersionId + ".json");
            if (File.Exists(versionJson))
            {
                log("NeoForge " + target.NeoForge + " is already installed.");
                return;
            }
            string java = opts.Java ?? FindJava();
            if (java == null)
                throw new Exception("Couldn't find Java. Start Minecraft once from the Minecraft Launcher (it downloads its own Java), then run this again.");
            string jar = Path.Combine(Path.GetTempPath(), "neoforge-" + target.NeoForge + "-installer.jar");
            log("Downloading NeoForge " + target.NeoForge + "...");
            DownloadFile(Program.NeoForgeMaven + target.NeoForge + "/neoforge-" + target.NeoForge + "-installer.jar", jar);
            log("Installing NeoForge " + target.NeoForge + " (this takes a minute)...");
            var psi = new ProcessStartInfo(java, "-jar \"" + jar + "\" --install-client \"" + opts.MinecraftDir + "\"")
            {
                UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true, RedirectStandardError = true,
                WorkingDirectory = Path.GetTempPath()
            };
            using (var p = Process.Start(psi))
            {
                p.OutputDataReceived += (s, e) => { if (e.Data != null && e.Data.Trim().Length > 0) log("  " + e.Data); };
                p.ErrorDataReceived += (s, e) => { if (e.Data != null && e.Data.Trim().Length > 0) log("  " + e.Data); };
                p.BeginOutputReadLine();
                p.BeginErrorReadLine();
                p.WaitForExit();
                if (p.ExitCode != 0 || !File.Exists(versionJson))
                    throw new Exception("NeoForge's installer failed (exit code " + p.ExitCode + ").");
            }
            try { File.Delete(jar); } catch (IOException) { }
            log("NeoForge " + target.NeoForge + " installed.");
        }

        /// <summary>
        /// A Java to run NeoForge's installer with: the runtimes the Minecraft Launcher downloads (Microsoft Store and
        /// classic launcher), then JAVA_HOME, then the PATH. The newest one found wins.
        /// </summary>
        public static string FindJava()
        {
            var roots = new List<string>
            {
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    @"Packages\Microsoft.4297127D64EC6_8wekyb3d8bbwe\LocalCache\Local\runtime"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), @".minecraft\runtime"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), @"Minecraft Launcher\runtime"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), @"Minecraft Launcher\runtime"),
            };
            var found = new List<string>();
            foreach (var root in roots.Where(Directory.Exists))
            {
                try { found.AddRange(Directory.GetFiles(root, "java.exe", SearchOption.AllDirectories)); }
                catch (Exception) { }
            }
            string home = Environment.GetEnvironmentVariable("JAVA_HOME");
            if (home != null && File.Exists(Path.Combine(home, @"bin\java.exe"))) found.Add(Path.Combine(home, @"bin\java.exe"));
            if (found.Count == 0) found.Add("java"); // the PATH, if any
            string best = null;
            int bestMajor = 0;
            foreach (var j in found)
            {
                int major = JavaMajor(j);
                if (major > bestMajor) { best = j; bestMajor = major; }
            }
            return bestMajor >= 21 ? best : null;
        }

        static int JavaMajor(string java)
        {
            try
            {
                var psi = new ProcessStartInfo(java, "-version")
                { UseShellExecute = false, CreateNoWindow = true, RedirectStandardError = true, RedirectStandardOutput = true };
                using (var p = Process.Start(psi))
                {
                    string text = p.StandardError.ReadToEnd() + p.StandardOutput.ReadToEnd();
                    p.WaitForExit(15000);
                    var m = Regex.Match(text, "version \"(\\d+)(\\.(\\d+))?");
                    if (!m.Success) return 0;
                    int major = int.Parse(m.Groups[1].Value);
                    return major == 1 && m.Groups[3].Success ? int.Parse(m.Groups[3].Value) : major;
                }
            }
            catch (Exception) { return 0; }
        }

        /// <summary>Adds (or updates) the launcher profile, keeping everything else in the file as it was.</summary>
        void AddProfile(Target target, string gameDir, string current)
        {
            if (LauncherRunning() && String.Equals(Path.GetFullPath(opts.MinecraftDir).TrimEnd(Path.DirectorySeparatorChar),
                    Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), ".minecraft"),
                    StringComparison.OrdinalIgnoreCase))
                throw new IOException("Close the Minecraft Launcher before updating profiles.");
            var js = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
            var root = (Dictionary<string, object>)js.DeserializeObject(File.ReadAllText(ProfilesFile));
            if (!root.ContainsKey("profiles")) root["profiles"] = new Dictionary<string, object>();
            var profiles = (Dictionary<string, object>)root["profiles"];
            string now = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffZ");
            Dictionary<string, object> p;
            if (profiles.ContainsKey(target.ProfileKey)) p = (Dictionary<string, object>)profiles[target.ProfileKey];
            else if (profiles.ContainsKey(target.LegacyKey))
            {
                p = (Dictionary<string, object>)profiles[target.LegacyKey];
                profiles.Remove(target.LegacyKey);
                profiles[target.ProfileKey] = p;
                if (root.ContainsKey("selectedProfile") && target.LegacyKey.Equals(root["selectedProfile"]))
                    root["selectedProfile"] = target.ProfileKey;
            }
            else profiles[target.ProfileKey] = p = new Dictionary<string, object> { { "created", now } };
            p["name"] = target.ProfileName;
            p["type"] = "custom";
            p["lastVersionId"] = target.VersionId;
            p["gameDir"] = current;
            if (!p.ContainsKey("icon")) p["icon"] = "Furnace";
            p["lastUsed"] = now;
            if (!p.ContainsKey("javaArgs")) p["javaArgs"] = "-Xmx4G -XX:+UnlockExperimentalVMOptions -XX:+UseG1GC";
            // Rename the whole version folder so saves, settings and third-party mods stay together.
            // Never merge two directories. Roll the rename back if the profile write fails.
            string temp = ProfilesFile + "." + Guid.NewGuid().ToString("N") + ".tmp";
            bool moved = false;
            try
            {
                File.WriteAllText(temp, js.Serialize(root), new UTF8Encoding(false));
                if (gameDir != current)
                {
                    Directory.Move(gameDir, current);
                    moved = true;
                }
                File.Replace(temp, ProfilesFile, ProfilesFile + ".bak-" + target.ProfileKey);
            }
            catch
            {
                if (moved) Directory.Move(current, gameDir);
                throw;
            }
            finally { if (File.Exists(temp)) File.Delete(temp); }
            log("Added the \"" + target.ProfileName + "\" profile to the Minecraft Launcher.");
        }

        // ---- downloads ------------------------------------------------------------------------------------

        static WebClient Client()
        {
            var c = new WebClient();
            c.Headers[HttpRequestHeader.UserAgent] = "TurtsMinecraftButFunInstaller/1.2";
            return c;
        }

        static string DownloadString(string url)
        {
            using (var c = Client()) return c.DownloadString(url);
        }

        static void DownloadFile(string url, string dest)
        {
            string tmp = dest + ".part";
            using (var c = Client()) c.DownloadFile(url, tmp);
            if (File.Exists(dest)) File.Delete(dest);
            File.Move(tmp, dest);
        }
    }

    /// <summary>The window: pick a Minecraft version, press Install, watch the log.</summary>
    sealed class MainForm : Form
    {
        readonly Options opts;
        readonly ComboBox launcher = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 300 };
        readonly Label hint = new Label { AutoSize = true, Padding = new Padding(0, 5, 0, 0) };
        readonly ComboBox versions = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 300 };
        readonly Button install = new Button { Text = "Install", Width = 110, Height = 30 };
        readonly TextBox output = new TextBox { Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Vertical, Dock = DockStyle.Fill };
        List<Target> targets;

        public MainForm(Options opts)
        {
            this.opts = opts;
            Text = "Turt's Minecraft But Fun Installer";
            Width = 620;
            Height = 465;
            MinimumSize = new Size(620, 360);
            StartPosition = FormStartPosition.CenterScreen;
            Font = new Font("Segoe UI", 9.5f);
            var top = new TableLayoutPanel { Dock = DockStyle.Top, AutoSize = true, Padding = new Padding(10, 10, 10, 0), ColumnCount = 3 };
            launcher.Items.AddRange(new object[] { "Minecraft Launcher", "Lunar Client" });
            top.Controls.Add(new Label { Text = "Launcher", AutoSize = true, Padding = new Padding(0, 6, 4, 0) }, 0, 0);
            top.Controls.Add(launcher, 1, 0);
            top.Controls.Add(new Label { Text = "Minecraft version", AutoSize = true, Padding = new Padding(0, 6, 4, 0) }, 0, 1);
            top.Controls.Add(versions, 1, 1);
            top.Controls.Add(install, 2, 1);
            top.Controls.Add(hint, 0, 2);
            top.SetColumnSpan(hint, 3);
            launcher.SelectedIndexChanged += (s, e) => UpdateChoice();
            launcher.SelectedIndex = opts.LunarPack != null || !new Installer(opts, Log).MinecraftInstalled() ? 1 : 0;
            var body = new Panel { Dock = DockStyle.Fill, Padding = new Padding(10) };
            body.Controls.Add(output);
            Controls.Add(body);
            Controls.Add(top);
            install.Enabled = false;
            install.Click += (s, e) => StartInstall();
            Shown += (s, e) => Load();
        }

        void Log(string line)
        {
            if (InvokeRequired) { BeginInvoke(new Action<string>(Log), line); return; }
            output.AppendText(line + Environment.NewLine);
        }

        void UpdateChoice()
        {
            bool lunar = launcher.SelectedIndex == 1;
            install.Text = lunar ? "Save pack" : "Install";
            hint.Text = lunar ? "Drag the saved .mrpack into Lunar Client > Modpacks. Uses NeoForge without Lunar features."
                              : "Close Minecraft and the Minecraft Launcher before installing.";
        }

        new void Load()
        {
            var probe = new Installer(opts, Log);
            Log("Getting the latest Minecraft But Fun release...");
            new Thread(() =>
            {
                try
                {
                    var t = probe.Targets();
                    BeginInvoke(new Action(() =>
                    {
                        targets = t;
                        foreach (var x in t) versions.Items.Add(x.Label);
                        versions.SelectedIndex = 0;
                        install.Enabled = true;
                        Log("Choose a launcher and Minecraft version.");
                    }));
                }
                catch (Exception e) { Log("Couldn't reach the release: " + e.Message); }
            }) { IsBackground = true }.Start();
        }

        void StartInstall()
        {
            var target = targets[versions.SelectedIndex];
            bool lunar = launcher.SelectedIndex == 1;
            opts.LunarPack = null;
            if (lunar)
            {
                using (var dialog = new SaveFileDialog {
                    Title = "Save Lunar Client modpack", Filter = "Modrinth pack (*.mrpack)|*.mrpack",
                    FileName = target.ProfileKey + ".mrpack", DefaultExt = "mrpack", OverwritePrompt = true
                })
                {
                    if (dialog.ShowDialog(this) != DialogResult.OK) return;
                    opts.LunarPack = dialog.FileName;
                }
            }
            else if (!new Installer(opts, Log).MinecraftInstalled() || Installer.LauncherRunning())
            {
                MessageBox.Show(this, "Open Minecraft Java Edition once, then close Minecraft and its launcher before installing.",
                    Text, MessageBoxButtons.OK, MessageBoxIcon.Warning);
                return;
            }
            install.Enabled = versions.Enabled = launcher.Enabled = false;
            new Thread(() =>
            {
                try
                {
                    if (!new Installer(opts, Log).Run(target.Minecraft)) return;
                    string message = lunar
                        ? "Saved " + opts.LunarPack + "\n\nDrag this file into Lunar Client's Modpacks tab, then launch the pack."
                        : "Turt's Minecraft But Fun is installed.\n\nOpen the Minecraft Launcher, pick \"" + target.ProfileName + "\" and press Play.";
                    BeginInvoke(new Action(() => MessageBox.Show(this, message, Text, MessageBoxButtons.OK, MessageBoxIcon.Information)));
                }
                catch (Exception e) { Log("Failed: " + e.Message); }
                finally { BeginInvoke(new Action(() => { install.Enabled = versions.Enabled = launcher.Enabled = true; })); }
            }) { IsBackground = true }.Start();
        }
    }
}
