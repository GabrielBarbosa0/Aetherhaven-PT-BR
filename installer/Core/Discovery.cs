using System.IO.Compression;
using System.Text.Json;

namespace Aetherhaven.Installer;

public sealed record ModTarget(string Path, string Version)
{
    public bool Supported => Version == "5.0.4";
    public override string ToString() => $"{Version} — {Path}";
}

public sealed record ScanResult(IReadOnlyList<ModTarget> Targets, IReadOnlyList<string> Warnings);

public static class Discovery
{
    // Only direct, named locations. Never recurse through a drive.
    public static IEnumerable<string> KnownRoots()
    {
        var roots = new List<string> {
            System.IO.Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Hytale"),
            System.IO.Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Hytale"),
            System.IO.Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), "Hytale")
        };
        foreach (var drive in DriveInfo.GetDrives())
        {
            if (drive.DriveType != DriveType.Fixed || !drive.IsReady) continue;
            roots.Add(System.IO.Path.Combine(drive.RootDirectory.FullName, "Games", "Hytale"));
            roots.Add(System.IO.Path.Combine(drive.RootDirectory.FullName, "Hytale"));
        }
        return roots.Distinct(StringComparer.OrdinalIgnoreCase).Where(Directory.Exists);
    }

    public static ModTarget? Inspect(string path)
    {
        using var archive = ZipFile.OpenRead(path);
        var entry = archive.GetEntry("manifest.json");
        if (entry is null) return null;
        using var stream = entry.Open();
        using var document = JsonDocument.Parse(stream);
        var root = document.RootElement;
        if (!root.TryGetProperty("Group", out var group) || group.GetString() != "Hexvane" ||
            !root.TryGetProperty("Name", out var name) || name.GetString() != "Aetherhaven") return null;
        return new ModTarget(System.IO.Path.GetFullPath(path),
            root.TryGetProperty("Version", out var version) ? version.GetString() ?? "desconhecida" : "desconhecida");
    }

    public static ScanResult Scan(IEnumerable<string> roots, CancellationToken token = default)
    {
        var targets = new Dictionary<string, ModTarget>(StringComparer.OrdinalIgnoreCase);
        var warnings = new List<string>();
        var folders = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var input in roots)
        {
            token.ThrowIfCancellationRequested();
            var root = System.IO.Path.GetFullPath(input);
            if (!Directory.Exists(root)) { warnings.Add($"Pasta não encontrada: {root}"); continue; }
            try
            {
                if (IsLink(root)) { warnings.Add($"Atalho de pasta ignorado: {root}"); continue; }
                // Selected folder may itself be Mods, UserData, a world or the Hytale root.
                folders.Add(root);
                folders.Add(System.IO.Path.Combine(root, "Mods"));
                folders.Add(System.IO.Path.Combine(root, "UserData", "Mods"));
                AddWorlds(System.IO.Path.Combine(root, "Saves"));
                AddWorlds(System.IO.Path.Combine(root, "UserData", "Saves"));
            }
            catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
            { warnings.Add($"{root}: {ex.Message}"); }

            void AddWorlds(string saves)
            {
                if (!Directory.Exists(saves) || IsLink(saves)) return;
                foreach (var world in Directory.EnumerateDirectories(saves))
                {
                    token.ThrowIfCancellationRequested();
                    if (!IsLink(world)) folders.Add(System.IO.Path.Combine(world, "mods"));
                }
            }
        }
        foreach (var folder in folders)
        {
            token.ThrowIfCancellationRequested();
            try
            {
                if (!Directory.Exists(folder) || IsLink(folder)) continue;
                foreach (var jar in Directory.EnumerateFiles(folder, "*.jar", SearchOption.TopDirectoryOnly))
                {
                    token.ThrowIfCancellationRequested();
                    try
                    {
                        if (IsLink(jar)) continue;
                        var target = Inspect(jar);
                        if (target != null) targets[target.Path] = target;
                    }
                    catch (Exception ex) when (ex is IOException or InvalidDataException or JsonException or UnauthorizedAccessException)
                    { warnings.Add($"Não foi possível ler {jar}: {ex.Message}"); }
                }
            }
            catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
            { warnings.Add($"{folder}: {ex.Message}"); }
        }
        return new ScanResult(targets.Values.OrderBy(t => t.Path).ToArray(), warnings);
    }

    internal static bool IsLink(string path) => (File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0;
}
