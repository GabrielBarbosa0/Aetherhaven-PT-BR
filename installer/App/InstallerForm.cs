using System.Diagnostics;

namespace Aetherhaven.Installer.App;

public sealed class InstallerForm : Form
{
    private readonly TextBox location = new() { Dock = DockStyle.Fill, PlaceholderText = "Selecione a pasta do Hytale, UserData, Mods ou um mundo" };
    private readonly CheckedListBox targets = new() { Dock = DockStyle.Fill, CheckOnClick = true, HorizontalScrollbar = true };
    private readonly TextBox log = new() { Dock = DockStyle.Fill, Multiline = true, ReadOnly = true, ScrollBars = ScrollBars.Vertical };
    private readonly CheckBox closed = new() { Text = "Fechei o Hytale e o servidor antes de instalar ou restaurar.", AutoSize = true };
    private readonly Button detect = new() { Text = "Detectar Hytale", AutoSize = true };
    private readonly Button browse = new() { Text = "Selecionar pasta…", AutoSize = true };
    private readonly Button scan = new() { Text = "Verificar pasta", AutoSize = true };
    private readonly Button install = new() { Text = "Instalar tradução", AutoSize = true };
    private readonly Button restore = new() { Text = "Restaurar backup…", AutoSize = true };
    private readonly Button cancel = new() { Text = "Cancelar", AutoSize = true, Enabled = false };
    private readonly ProgressBar progress = new() { Dock = DockStyle.Fill, Height = 18 };
    private CancellationTokenSource? operation;
    private string? lastBackup;

    public InstallerForm(bool autoDetect = true)
    {
        Text = "Aetherhaven • Tradução pt-BR";
        Font = new Font("Segoe UI", 10);
        ClientSize = new Size(920, 660);
        MinimumSize = new Size(760, 600);
        StartPosition = FormStartPosition.CenterScreen;
        var layout = new TableLayoutPanel { Dock = DockStyle.Fill, Padding = new Padding(22), ColumnCount = 1, RowCount = 10 };
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 44));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 56));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 36));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 42));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 28));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 55));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 34));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 44));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 24));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 45));
        layout.Controls.Add(new Label { Text = "Aetherhaven em português brasileiro", AutoSize = true, Font = new Font(Font.FontFamily, 19, FontStyle.Bold) }, 0, 0);
        layout.Controls.Add(new Label { Text = "Instalador comunitário • Aetherhaven 5.0.4 • Windows x64\nAplica a tradução ao JAR existente e cria um backup. Os arquivos do mundo são preservados.", Dock = DockStyle.Fill }, 0, 1);
        layout.Controls.Add(location, 0, 2);
        layout.Controls.Add(Buttons(detect, browse, scan), 0, 3);
        layout.Controls.Add(new Label { Text = "Marque as cópias do mod que deseja atualizar:", AutoSize = true }, 0, 4);
        layout.Controls.Add(targets, 0, 5);
        layout.Controls.Add(closed, 0, 6);
        layout.Controls.Add(Buttons(install, restore, cancel), 0, 7);
        layout.Controls.Add(progress, 0, 8);
        layout.Controls.Add(log, 0, 9);
        Controls.Add(layout);
        detect.Click += async (_, _) => await Run(async token =>
        {
            var roots = Discovery.KnownRoots().ToArray();
            Log("Verificando apenas: " + string.Join("; ", roots));
            await Scan(roots, token);
        });
        browse.Click += async (_, _) =>
        {
            using var dialog = new FolderBrowserDialog { Description = "Selecione a pasta do Hytale, UserData, Mods ou do mundo", UseDescriptionForTitle = true };
            if (dialog.ShowDialog(this) != DialogResult.OK) return;
            location.Text = dialog.SelectedPath;
            await Run(token => Scan([dialog.SelectedPath], token));
        };
        scan.Click += async (_, _) => await Run(token => Scan([location.Text], token));
        install.Click += async (_, _) => await Install();
        restore.Click += async (_, _) => await Restore();
        cancel.Click += (_, _) => operation?.Cancel();
        targets.ItemCheck += (_, e) =>
        {
            if (targets.Items[e.Index] is ModTarget target && !target.Supported)
            { e.NewValue = CheckState.Unchecked; Log($"Versão {target.Version} não suportada: {target.Path}"); }
        };
        FormClosing += (_, e) =>
        {
            if (operation != null) { e.Cancel = true; Log("Aguarde a operação terminar ou use Cancelar."); }
        };
        if (autoDetect) Shown += (_, _) => detect.PerformClick();
    }

    private static FlowLayoutPanel Buttons(params Control[] controls)
    {
        var panel = new FlowLayoutPanel { Dock = DockStyle.Fill, WrapContents = false };
        panel.Controls.AddRange(controls);
        return panel;
    }

    private void Log(string message) => log.AppendText(message + Environment.NewLine);

    private async Task Scan(IEnumerable<string> roots, CancellationToken token)
    {
        var result = await Task.Run(() => Discovery.Scan(roots, token), token);
        targets.Items.Clear();
        foreach (var target in result.Targets) targets.Items.Add(target, false);
        foreach (var warning in result.Warnings) Log(warning);
        Log(result.Targets.Count == 0
            ? "Nenhum Aetherhaven encontrado. Selecione a pasta manualmente. Não fazemos busca pelo disco inteiro."
            : $"{result.Targets.Count} cópia(s) encontrada(s). Selecione os destinos desejados.");
        if (string.IsNullOrWhiteSpace(location.Text) && result.Targets.Count > 0)
            location.Text = Path.GetDirectoryName(result.Targets[0].Path);
    }

    private bool Ready()
    {
        if (!closed.Checked)
        { MessageBox.Show(this, "Feche o Hytale/servidor e marque a confirmação.", "Antes de continuar"); return false; }
        var running = false;
        foreach (var p in Process.GetProcesses())
        {
            using (p)
            {
                try { running |= p.ProcessName.StartsWith("Hytale", StringComparison.OrdinalIgnoreCase); }
                catch (InvalidOperationException) { /* Process exited during enumeration. */ }
            }
        }
        if (running) { MessageBox.Show(this, "Ainda há um processo do Hytale aberto. Feche-o e tente novamente.", "Hytale aberto"); return false; }
        return true;
    }

    private async Task Install()
    {
        var selected = targets.CheckedItems.Cast<ModTarget>().ToArray();
        if (selected.Length == 0) { MessageBox.Show(this, "Selecione pelo menos uma cópia do mod.", "Selecione o destino"); return; }
        if (!Ready()) return;
        if (MessageBox.Show(this,
            "Aplicar pt-BR às cópias abaixo?\n\n" + string.Join("\n", selected.Select(t => t.Path)) +
            "\n\nCada JAR será substituído no mesmo caminho, com backup fora da pasta de mods.\nO pacote também usa pt-BR nos textos de fallback en-US.",
            "Confirmar instalação", MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes) return;
        await Run(async token =>
        {
            var reporter = new Progress<string>(Log);
            var payload = Program.Payload();
            var done = 0;
            foreach (var target in selected)
            {
                token.ThrowIfCancellationRequested();
                Log("Destino: " + target.Path);
                // Each destination is its own transaction. Stop on failure, keep earlier backups.
                var result = await Task.Run(() => PackageInstaller.Install(target.Path, payload, reporter, token), token);
                lastBackup = result.BackupRecordPath;
                done++;
                Log($"Concluído ({done}/{selected.Length}). Backup: {lastBackup}");
            }
            Log("Instalação concluída. Reabra o Hytale para testar a tradução.");
        });
    }

    private async Task Restore()
    {
        if (!Ready()) return;
        using var dialog = new OpenFileDialog { Title = "Selecione o backup.json gerado pelo instalador", Filter = "Registro de backup|backup.json", CheckFileExists = true };
        if (lastBackup != null) dialog.InitialDirectory = Path.GetDirectoryName(lastBackup);
        else if (targets.SelectedItem is ModTarget target) dialog.InitialDirectory = PackageInstaller.BackupRoot(target.Path);
        if (dialog.ShowDialog(this) != DialogResult.OK) return;
        await Run(async token =>
        {
            var record = await Task.Run(() => PackageInstaller.ReadBackup(dialog.FileName), token);
            if (MessageBox.Show(this, $"Restaurar o JAR anterior?\n\n{record.Target}\n\nA versão atual também será salva em um novo backup.",
                "Confirmar restauração", MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes) return;
            var result = await Task.Run(() => PackageInstaller.Restore(dialog.FileName, token), token);
            lastBackup = result.BackupRecordPath;
            Log("Restauração concluída. Backup da versão substituída: " + lastBackup);
        });
    }

    private async Task Run(Func<CancellationToken, Task> action)
    {
        if (operation != null) return;
        operation = new CancellationTokenSource();
        foreach (var c in new Control[] { detect, browse, scan, install, restore, location, targets, closed }) c.Enabled = false;
        cancel.Enabled = true;
        progress.Style = ProgressBarStyle.Marquee;
        try { await action(operation.Token); }
        catch (OperationCanceledException) { Log("Operação cancelada. Destinos já concluídos mantêm seus backups."); }
        catch (Exception ex) { Log("Falha: " + ex.Message); MessageBox.Show(this, ex.Message, "Não foi possível concluir", MessageBoxButtons.OK, MessageBoxIcon.Error); }
        finally
        {
            operation.Dispose(); operation = null;
            foreach (var c in new Control[] { detect, browse, scan, install, restore, location, targets, closed }) c.Enabled = true;
            cancel.Enabled = false; progress.Style = ProgressBarStyle.Blocks;
        }
    }
}
