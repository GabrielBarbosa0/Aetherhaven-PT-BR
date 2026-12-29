using System.Reflection;
using Aetherhaven.Installer;

namespace Aetherhaven.Installer.App;

internal static class Program
{
    [STAThread]
    private static void Main()
    {
        ApplicationConfiguration.Initialize();
        Application.Run(new InstallerForm());
    }

    internal static IReadOnlyList<PayloadEntry> Payload()
    {
        var assembly = Assembly.GetExecutingAssembly();
        return assembly.GetManifestResourceNames().Where(n => n.StartsWith("payload/") && n != "payload/manifest.json")
            .Select(n => new PayloadEntry(n["payload/".Length..].Replace('\\', '/'),
                () => assembly.GetManifestResourceStream(n) ?? throw new IOException($"Recurso ausente: {n}"))).ToArray();
    }
}
