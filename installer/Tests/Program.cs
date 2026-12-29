using System.IO.Compression;
using System.Text;
using Aetherhaven.Installer;
using Aetherhaven.Installer.App;

internal static class Program
{
    private static int count;
    [STAThread]
    private static void Main(string[] args)
    {
        var repo = Path.GetFullPath(args[0]);
        var temp = Path.Combine(Path.GetTempPath(), "Aetherhaven-installer-tests-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(temp);
        Console.WriteLine("Test fixtures: " + temp);
        var target = MakeJar(Path.Combine(temp, "Hytale", "UserData", "Mods", "mod.jar"));
        MakeJar(Path.Combine(temp, "Hytale", "UserData", "Saves", "World", "mods", "mod.jar"));
        MakeJar(Path.Combine(temp, "Hytale", "unrelated", "deep", "mod.jar"));
        Check(Discovery.Scan([Path.Combine(temp, "Hytale")]).Targets.Count == 2, "bounded discovery includes worlds, excludes unrelated directories");
        Check(Discovery.Scan([Path.GetDirectoryName(target)!]).Targets.Count == 1, "manual Mods folder");
        var payload = new[] { Entry("Server/Languages/pt-BR/test.lang", "nome=Olá"), Entry("new.txt", "novo") };
        var before = PackageInstaller.Hash(target);
        var result = PackageInstaller.Install(target, payload);
        using (var zip = ZipFile.OpenRead(target))
        {
            Check(Read(zip, "Server/Languages/en-US/test.lang") == "nome=Olá", "English fallback receives Portuguese");
            Check(Read(zip, "untouched.txt") == "preserved", "unrelated content preserved");
        }
        PackageInstaller.Restore(result.BackupRecordPath);
        Check(PackageInstaller.Hash(target) == before, "restore is byte-identical");
        var savedFolder = Path.Combine(PackageInstaller.BackupRoot(target), "original-guardado");
        Directory.CreateDirectory(savedFolder);
        var savedJar = Path.Combine(savedFolder, "Aetherhaven-5.0.4.jar");
        File.Copy(target, savedJar);
        Check(PackageInstaller.ListBackups(target).Any(c => c.Path == savedJar && c.Available), "saved original appears in backup list");
        PackageInstaller.Install(target, payload);
        PackageInstaller.RestoreSavedJar(target, savedJar);
        Check(PackageInstaller.Hash(target) == before, "saved original restores byte-identically");
        Reject(() => PackageInstaller.Install(target, [Entry("../bad", "bad")]), "invalid payload rejected");
        Reject(() => PackageInstaller.Install(target, payload, token: new CancellationToken(true)), "cancellation leaves original");
        Check(PackageInstaller.Hash(target) == before, "failed operations preserve original");
        var duplicate = MakeJar(Path.Combine(Path.GetDirectoryName(target)!, "extra.jar"));
        Reject(() => PackageInstaller.Install(target, payload), "duplicate mod rejected");
        File.Move(duplicate, duplicate + ".fixture");
        var wrong = MakeJar(Path.Combine(temp, "wrong", "mod.jar"), "6.0.0");
        Reject(() => PackageInstaller.Install(wrong, payload), "unsupported version rejected");
        result = PackageInstaller.Install(target, payload);
        using (var zip = ZipFile.Open(target, ZipArchiveMode.Update)) zip.CreateEntry("external-change");
        Reject(() => PackageInstaller.Restore(result.BackupRecordPath), "restore refuses later modifications");
        File.AppendAllText(Path.Combine(Path.GetDirectoryName(result.BackupRecordPath)!, "mod.jar.bak"), "tampered");
        Reject(() => PackageInstaller.ReadBackup(result.BackupRecordPath), "tampered backup rejected");

        var assembly = typeof(InstallerForm).Assembly;
        var bundled = assembly.GetManifestResourceNames().Where(n => n.StartsWith("payload/")).ToArray();
        var overlay = Directory.GetFiles(Path.Combine(repo, "overlay"), "*", SearchOption.AllDirectories);
        Check(bundled.Length == overlay.Length, "all overlay files embedded");
        var fullPayload = bundled.Select(n => new PayloadEntry(n[8..].Replace('\\', '/'), () => assembly.GetManifestResourceStream(n)!)).ToArray();
        foreach (var entry in fullPayload)
        {
            using var stream = entry.Open();
            using var file = File.OpenRead(Path.Combine(repo, "overlay", entry.Name));
            if (!System.Security.Cryptography.SHA256.HashData(stream).SequenceEqual(System.Security.Cryptography.SHA256.HashData(file)))
                throw new Exception("Embedded content differs: " + entry.Name);
        }
        Check(true, "embedded payload matches overlay bytes");
        var original = Path.Combine(repo, "original", "Aetherhaven-5.0.4.jar");
        if (File.Exists(original))
        {
            var realCopy = Path.Combine(temp, "actual", "Mods", "mod.jar");
            Directory.CreateDirectory(Path.GetDirectoryName(realCopy)!);
            File.Copy(original, realCopy);
            var installed = PackageInstaller.Install(realCopy, fullPayload.Where(e => e.Name != "manifest.json").ToArray());
            using (var source = ZipFile.OpenRead(original))
            using (var patched = ZipFile.OpenRead(realCopy))
                Check(source.Entries.All(e => patched.GetEntry(e.FullName) != null), "real JAR retains every original entry");
            using (var patched = ZipFile.OpenRead(realCopy))
                foreach (var entry in patched.Entries)
                {
                    using var input = entry.Open();
                    _ = System.Security.Cryptography.SHA256.HashData(input);
                }
            Check(true, "every entry in real patched JAR is readable");
            PackageInstaller.Restore(installed.BackupRecordPath);
            Check(PackageInstaller.Hash(original) == PackageInstaller.Hash(realCopy), "real JAR install and restore");
        }
        ApplicationConfiguration.Initialize();
        using var form = new InstallerForm(autoDetect: false);
        form.StartPosition = FormStartPosition.Manual;
        form.Location = new System.Drawing.Point(-10000, -10000);
        form.ShowInTaskbar = false;
        form.Show();
        Application.DoEvents();
        using var bitmap = new System.Drawing.Bitmap(form.Width, form.Height);
        form.DrawToBitmap(bitmap, new System.Drawing.Rectangle(0, 0, form.Width, form.Height));
        var preview = Path.Combine(repo, "build", "installer-preview.png");
        Directory.CreateDirectory(Path.GetDirectoryName(preview)!);
        bitmap.Save(preview);
        Check(true, "form instantiated and rendered");
        Console.WriteLine($"PASS: {count} checks. Preview: {preview}");
        // Keep isolated fixtures for inspection; never delete a user-provided directory.
    }
    private static PayloadEntry Entry(string name, string text) => new(name, () => new MemoryStream(Encoding.UTF8.GetBytes(text)));
    private static string MakeJar(string path, string version = "5.0.4")
    {
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        using var zip = ZipFile.Open(path, ZipArchiveMode.Create);
        using (var writer = new StreamWriter(zip.CreateEntry("manifest.json").Open()))
            writer.Write($"{{\"Group\":\"Hexvane\",\"Name\":\"Aetherhaven\",\"Version\":\"{version}\"}}");
        using (var writer = new StreamWriter(zip.CreateEntry("untouched.txt").Open())) writer.Write("preserved");
        return path;
    }
    private static string Read(ZipArchive zip, string name) { using var reader = new StreamReader(zip.GetEntry(name)!.Open()); return reader.ReadToEnd(); }
    private static void Check(bool success, string name) { if (!success) throw new Exception(name); count++; Console.WriteLine("PASS " + name); }
    private static void Reject(Action action, string name)
    {
        try { action(); }
        catch (Exception e) when (e is InvalidDataException or OperationCanceledException) { Check(true, name); return; }
        throw new Exception("Expected rejection: " + name);
    }
}
