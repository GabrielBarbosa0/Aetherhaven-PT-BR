using System.IO.Compression;
using System.Security.Cryptography;
using System.Text.Json;

namespace Aetherhaven.Installer;

public sealed record PayloadEntry(string Name, Func<Stream> Open);
public sealed record BackupRecord(int Format, string Target, string BackupFile, string BeforeHash, string AfterHash);
public sealed record InstallResult(string Target, string BackupRecordPath);
public sealed record BackupChoice(string Path, string Label, bool Managed, bool Available);

public static class PackageInstaller
{
    public static string Hash(string path)
    {
        using var file = File.OpenRead(path);
        return Convert.ToHexString(SHA256.HashData(file));
    }

    public static string BackupRoot(string target) =>
        Path.Combine(Path.GetDirectoryName(Path.GetDirectoryName(Path.GetFullPath(target)))!, "Aetherhaven-ptBR-backups");

    public static InstallResult Install(string target, IReadOnlyList<PayloadEntry> payload,
        IProgress<string>? progress = null, CancellationToken token = default)
    {
        target = Path.GetFullPath(target);
        ValidateTarget(target);
        if (payload.Count == 0) throw new InvalidDataException("O instalador não contém arquivos de tradução.");
        var names = new HashSet<string>(StringComparer.Ordinal);
        foreach (var item in payload)
        {
            ValidateEntryName(item.Name);
            if (!names.Add(item.Name)) throw new InvalidDataException($"Arquivo duplicado no pacote: {item.Name}");
        }
        var stage = Path.Combine(Path.GetDirectoryName(target)!, $".aetherhaven-{Guid.NewGuid():N}.tmp");
        try
        {
            progress?.Report("Preparando cópia temporária...");
            string before;
            // Build a fresh ZIP: Update mode can leave stale local headers in large JARs.
            using (var source = new FileStream(target, FileMode.Open, FileAccess.Read, FileShare.Read))
            {
                before = Convert.ToHexString(SHA256.HashData(source));
                source.Position = 0;
                using var original = new ZipArchive(source, ZipArchiveMode.Read, leaveOpen: true);
                if (original.Entries.GroupBy(e => e.FullName).Any(g => g.Count() > 1))
                    throw new InvalidDataException("O JAR contém entradas duplicadas.");
                if (original.Entries.Any(e => e.FullName.StartsWith("META-INF/", StringComparison.OrdinalIgnoreCase) &&
                    (e.FullName.EndsWith(".SF", StringComparison.OrdinalIgnoreCase) ||
                     e.FullName.EndsWith(".RSA", StringComparison.OrdinalIgnoreCase) ||
                     e.FullName.EndsWith(".DSA", StringComparison.OrdinalIgnoreCase))))
                    throw new InvalidDataException("JAR assinado não suportado por este instalador.");
                var replacements = new HashSet<string>(names, StringComparer.Ordinal);
                const string pt = "Server/Languages/pt-BR/";
                foreach (var item in payload.Where(p => p.Name.StartsWith(pt, StringComparison.Ordinal) && p.Name.EndsWith(".lang")))
                    replacements.Add("Server/Languages/en-US/" + item.Name[pt.Length..]);
                progress?.Report("Aplicando arquivos da tradução...");
                using var output = new FileStream(stage, FileMode.CreateNew, FileAccess.ReadWrite, FileShare.None);
                using var zip = new ZipArchive(output, ZipArchiveMode.Create, leaveOpen: true);
                foreach (var entry in original.Entries)
                {
                    token.ThrowIfCancellationRequested();
                    if (replacements.Contains(entry.FullName)) continue;
                    var copy = zip.CreateEntry(entry.FullName, CompressionLevel.Optimal);
                    copy.LastWriteTime = entry.LastWriteTime;
                    copy.ExternalAttributes = entry.ExternalAttributes;
                    using var input = entry.Open();
                    using var destination = copy.Open();
                    input.CopyTo(destination);
                }
                foreach (var item in payload)
                {
                    token.ThrowIfCancellationRequested();
                    Write(zip, item.Name, item.Open);
                    if (item.Name.StartsWith(pt, StringComparison.Ordinal) && item.Name.EndsWith(".lang"))
                        Write(zip, "Server/Languages/en-US/" + item.Name[pt.Length..], item.Open);
                }
            }
            progress?.Report("Verificando o pacote montado...");
            using (var zip = ZipFile.OpenRead(stage))
            {
                foreach (var entry in zip.Entries)
                {
                    token.ThrowIfCancellationRequested();
                    using var input = entry.Open();
                    _ = SHA256.HashData(input);
                }
                foreach (var item in payload)
                {
                    token.ThrowIfCancellationRequested();
                    CheckEntry(zip, item.Name, item.Open);
                    const string pt = "Server/Languages/pt-BR/";
                    if (item.Name.StartsWith(pt, StringComparison.Ordinal) && item.Name.EndsWith(".lang"))
                        CheckEntry(zip, "Server/Languages/en-US/" + item.Name[pt.Length..], item.Open);
                }
            }
            if (Discovery.Inspect(stage)?.Supported != true) throw new InvalidDataException("Manifesto final inválido.");
            token.ThrowIfCancellationRequested();
            progress?.Report("Salvando backup e substituindo o JAR...");
            return Commit(target, stage, before);
        }
        finally { if (File.Exists(stage)) File.Delete(stage); }
    }

    private static void Write(ZipArchive zip, string name, Func<Stream> open)
    {
        using var source = open();
        using var destination = zip.CreateEntry(name, CompressionLevel.Optimal).Open();
        source.CopyTo(destination);
    }

    private static void CheckEntry(ZipArchive zip, string name, Func<Stream> open)
    {
        var entry = zip.GetEntry(name) ?? throw new InvalidDataException($"Arquivo ausente: {name}");
        using var actual = entry.Open();
        using var expected = open();
        if (!SHA256.HashData(actual).SequenceEqual(SHA256.HashData(expected)))
            throw new InvalidDataException($"Falha ao validar: {name}");
    }

    private static void ValidateEntryName(string name)
    {
        if (string.IsNullOrWhiteSpace(name) || name.StartsWith('/') || name.Contains('\\') ||
            name.Contains(':') || name.Split('/').Any(part => part is ".." or "." or ""))
            throw new InvalidDataException($"Caminho inválido no pacote: {name}");
        if (name == "manifest.json") throw new InvalidDataException("O pacote não deve substituir o manifesto.");
    }

    private static void ValidateTarget(string target)
    {
        if (!target.EndsWith(".jar", StringComparison.OrdinalIgnoreCase) || Discovery.IsLink(target))
            throw new InvalidDataException("Selecione um arquivo JAR regular.");
        var mod = Discovery.Inspect(target);
        if (mod is null) throw new InvalidDataException("O arquivo não é o mod Hexvane/Aetherhaven.");
        if (!mod.Supported) throw new InvalidDataException($"Versão {mod.Version} não suportada. Use Aetherhaven 5.0.4.");
        foreach (var path in Directory.EnumerateFiles(Path.GetDirectoryName(target)!, "*.jar"))
        {
            if (Path.GetFullPath(path).Equals(target, StringComparison.OrdinalIgnoreCase)) continue;
            ModTarget? other;
            try { other = Discovery.Inspect(path); }
            catch (Exception ex) when (ex is InvalidDataException or JsonException) { continue; }
            if (other != null)
                throw new InvalidDataException($"Há outra cópia do Aetherhaven nesta pasta: {Path.GetFileName(path)}. Mova a cópia extra antes de continuar.");
        }
    }

    private static InstallResult Commit(string target, string stage, string before)
    {
        if (Hash(target) != before) throw new IOException("O JAR mudou durante a operação. Tente novamente com o jogo fechado.");
        var folder = Path.Combine(BackupRoot(target), DateTime.UtcNow.ToString("yyyyMMdd-HHmmss") + "-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        var backup = Path.Combine(folder, "mod.jar.bak");
        var recordPath = Path.Combine(folder, "backup.json");
        var record = new BackupRecord(1, target, "mod.jar.bak", before, Hash(stage));
        File.WriteAllText(recordPath, JsonSerializer.Serialize(record, new JsonSerializerOptions { WriteIndented = true }));
        // Atomic replacement on the same filesystem; failure leaves the target untouched.
        // The original bytes are saved by the filesystem, not reconstructed.
        File.Replace(stage, target, backup);
        return new InstallResult(target, recordPath);
    }

    public static BackupRecord ReadBackup(string recordPath)
    {
        var record = JsonSerializer.Deserialize<BackupRecord>(File.ReadAllText(recordPath))
            ?? throw new InvalidDataException("Registro de backup inválido.");
        if (record.Format != 1 || record.BackupFile != "mod.jar.bak" ||
            string.IsNullOrEmpty(record.Target) || !Path.IsPathFullyQualified(record.Target) ||
            !record.Target.EndsWith(".jar", StringComparison.OrdinalIgnoreCase))
            throw new InvalidDataException("Registro de backup não suportado.");
        var backup = Path.Combine(Path.GetDirectoryName(Path.GetFullPath(recordPath))!, record.BackupFile);
        if (Hash(backup) != record.BeforeHash) throw new InvalidDataException("O backup está corrompido ou foi modificado.");
        if (Discovery.Inspect(backup)?.Supported != true) throw new InvalidDataException("Backup incompatível.");
        return record;
    }

    public static IReadOnlyList<BackupChoice> ListBackups(string target)
    {
        target = Path.GetFullPath(target);
        var root = BackupRoot(target);
        if (!Directory.Exists(root)) return [];
        var choices = new List<BackupChoice>();
        foreach (var folder in Directory.EnumerateDirectories(root))
        {
            if (Discovery.IsLink(folder)) continue;
            var recordPath = Path.Combine(folder, "backup.json");
            if (File.Exists(recordPath))
            {
                try
                {
                    var record = ReadBackup(recordPath);
                    if (Path.GetFullPath(record.Target).Equals(target, StringComparison.OrdinalIgnoreCase))
                    {
                        var available = File.Exists(target) && Hash(target) == record.AfterHash;
                        choices.Add(new BackupChoice(recordPath,
                            $"{Directory.GetCreationTime(folder):dd/MM/yyyy HH:mm}  •  Backup automático  •  {(available ? "pronto para restaurar" : "JAR atual diferente")}", true, available));
                    }
                }
                catch (Exception ex) when (ex is IOException or InvalidDataException or JsonException or UnauthorizedAccessException)
                { choices.Add(new BackupChoice(recordPath, $"{Path.GetFileName(folder)}  •  backup inválido: {ex.Message}", true, false)); }
            }
            foreach (var jar in Directory.EnumerateFiles(folder, "*.jar", SearchOption.TopDirectoryOnly))
            {
                if (Discovery.IsLink(jar)) continue;
                try
                {
                    if (Discovery.Inspect(jar)?.Supported == true)
                        choices.Add(new BackupChoice(jar, $"{File.GetLastWriteTime(jar):dd/MM/yyyy HH:mm}  •  Arquivo guardado: {Path.GetFileName(jar)}", false, true));
                }
                catch (Exception ex) when (ex is IOException or InvalidDataException or JsonException) { /* Unrelated or damaged JAR. */ }
            }
        }
        return choices.OrderByDescending(c => c.Label).ToArray();
    }

    public static InstallResult RestoreSavedJar(string target, string savedJar, CancellationToken token = default)
    {
        target = Path.GetFullPath(target);
        savedJar = Path.GetFullPath(savedJar);
        var root = Path.GetFullPath(BackupRoot(target)).TrimEnd(Path.DirectorySeparatorChar) + Path.DirectorySeparatorChar;
        if (!savedJar.StartsWith(root, StringComparison.OrdinalIgnoreCase) || Discovery.IsLink(savedJar))
            throw new InvalidDataException("Selecione um JAR guardado na pasta de backups deste mod.");
        ValidateTarget(target);
        if (Discovery.Inspect(savedJar)?.Supported != true) throw new InvalidDataException("JAR de backup incompatível.");
        using (var zip = ZipFile.OpenRead(savedJar))
            foreach (var entry in zip.Entries)
            {
                token.ThrowIfCancellationRequested();
                using var input = entry.Open();
                _ = SHA256.HashData(input);
            }
        var before = Hash(target);
        var stage = Path.Combine(Path.GetDirectoryName(target)!, $".aetherhaven-{Guid.NewGuid():N}.tmp");
        try
        {
            File.Copy(savedJar, stage);
            if (Hash(savedJar) != Hash(stage)) throw new InvalidDataException("Falha ao copiar o JAR guardado.");
            token.ThrowIfCancellationRequested();
            return Commit(target, stage, before);
        }
        finally { if (File.Exists(stage)) File.Delete(stage); }
    }

    public static InstallResult Restore(string recordPath, CancellationToken token = default)
    {
        var record = ReadBackup(recordPath);
        ValidateTarget(record.Target);
        if (Hash(record.Target) != record.AfterHash)
            throw new InvalidDataException("O JAR instalado mudou desde este backup. A restauração foi interrompida para preservar essa alteração.");
        var stage = Path.Combine(Path.GetDirectoryName(record.Target)!, $".aetherhaven-{Guid.NewGuid():N}.tmp");
        try
        {
            File.Copy(Path.Combine(Path.GetDirectoryName(Path.GetFullPath(recordPath))!, record.BackupFile), stage);
            if (Hash(stage) != record.BeforeHash) throw new InvalidDataException("Falha ao copiar o backup.");
            token.ThrowIfCancellationRequested();
            return Commit(record.Target, stage, record.AfterHash);
        }
        finally { if (File.Exists(stage)) File.Delete(stage); }
    }
}
