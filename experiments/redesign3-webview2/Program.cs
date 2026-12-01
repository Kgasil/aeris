using System.Diagnostics;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

internal static class Program
{
    private const string Page = "https://aeris-probe.example/";
    private const string Script = Page + "probe.js";
    private const string OtherPage = "https://other-origin.example/";
    private const string ContentPolicy =
        "default-src 'none'; script-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'";

    private const string ProbeScript = """
        const bridge = chrome.webview;
        const session = document.body.dataset.session;
        const button = document.querySelector('button');
        bridge.addEventListener('message', ({data}) => {
          if (data.ok === true && data.session === session) {
            document.querySelector('[role="status"]').textContent = 'Ponte disponível';
          }
        });
        button.addEventListener('click', () => {
          bridge.postMessage({session: 'invalid-session', action: 'read-probe-status'});
          bridge.postMessage({session, action: 'other-action'});
          bridge.postMessage({session, action: 'read-probe-status', extra: true});
          bridge.postMessage({session, action: 'read-probe-status'});
        });
        button.focus();
        """;

    [STAThread]
    public static int Main(string[] args)
    {
        if (args.Length != 1 || Environment.GetEnvironmentVariable("GITHUB_ACTIONS") != "true")
        {
            Console.Error.WriteLine("Run this synthetic probe on GitHub Actions.");
            return 2;
        }

        var clock = Stopwatch.StartNew();
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        using var form = new Form { Text = "Aeris · WebView2 probe", Width = 660, Height = 420 };
        var view = new WebView2 { Dock = DockStyle.Fill };
        form.Controls.Add(view);
        int exitCode = 1;
        using var timeout = new System.Windows.Forms.Timer { Interval = 45000 };
        timeout.Tick += (_, _) =>
        {
            timeout.Stop();
            Console.Error.WriteLine("WebView2 probe timed out.");
            form.Close();
        };
        form.Shown += async (_, _) =>
        {
            timeout.Start();
            try
            {
                object report = await RunProbe(view, clock);
                File.WriteAllText(args[0], JsonSerializer.Serialize(report, new JsonSerializerOptions
                {
                    WriteIndented = true
                }));
                exitCode = 0;
            }
            catch (Exception error)
            {
                Console.Error.WriteLine(error);
            }
            finally
            {
                timeout.Stop();
                form.Close();
            }
        };
        Application.Run(form);
        return exitCode;
    }

    private static async Task<object> RunProbe(WebView2 view, Stopwatch clock)
    {
        string session = Convert.ToHexString(RandomNumberGenerator.GetBytes(16));
        string html = $$"""
            <!doctype html>
            <html lang="pt-BR">
            <head><meta charset="utf-8"><title>Aeris · ensaio local</title>
            <script src="/probe.js" defer></script></head>
            <body data-session="{{session}}">
            <main><h1>Aeris · ensaio local</h1><button type="button">Verificar ponte</button>
            <p role="status">Aguardando teste</p></main></body></html>
            """;
        string profile = Path.Combine(Path.GetTempPath(), "AerisWebViewProbe-" + Guid.NewGuid().ToString("N"));
        var options = new CoreWebView2EnvironmentOptions("--disable-background-networking");
        var environment = await CoreWebView2Environment.CreateAsync(userDataFolder: profile, options: options);
        await view.EnsureCoreWebView2Async(environment);
        CoreWebView2 core = view.CoreWebView2;
        var runtimeStartedMs = clock.Elapsed.TotalMilliseconds;
        core.Settings.AreDevToolsEnabled = false;
        core.Settings.AreHostObjectsAllowed = false;
        core.Settings.IsWebMessageEnabled = true;
        core.Settings.AreDefaultContextMenusEnabled = false;
        core.Settings.IsStatusBarEnabled = false;

        int allowedResources = 0;
        int rejectedResources = 0;
        core.AddWebResourceRequestedFilter("*", CoreWebView2WebResourceContext.All,
            CoreWebView2WebResourceRequestSourceKinds.All);
        core.WebResourceRequested += (_, eventArgs) =>
        {
            string uri = eventArgs.Request.Uri;
            bool allowed = eventArgs.Request.Method == "GET" && (uri == Page || uri == Script);
            if (!allowed)
            {
                rejectedResources++;
                eventArgs.Response = environment.CreateWebResourceResponse(
                    null, 403, "Forbidden", "Cache-Control: no-store");
                return;
            }
            allowedResources++;
            string type = uri == Page ? "text/html" : "text/javascript";
            var content = new MemoryStream(Encoding.UTF8.GetBytes(uri == Page ? html : ProbeScript));
            eventArgs.Response = environment.CreateWebResourceResponse(content, 200, "OK",
                $"Content-Type: {type}; charset=utf-8\r\nContent-Security-Policy: {ContentPolicy}\r\nCache-Control: no-store\r\nX-Content-Type-Options: nosniff");
        };

        var blockedNavigation = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        core.NavigationStarting += (_, eventArgs) =>
        {
            if (eventArgs.Uri == Page) return;
            eventArgs.Cancel = true;
            if (eventArgs.Uri == OtherPage) blockedNavigation.TrySetResult(true);
        };
        core.FrameNavigationStarting += (_, eventArgs) => eventArgs.Cancel = true;
        core.NewWindowRequested += (_, eventArgs) => eventArgs.Handled = true;
        core.DownloadStarting += (_, eventArgs) => eventArgs.Cancel = true;
        core.PermissionRequested += (_, eventArgs) => eventArgs.State = CoreWebView2PermissionState.Deny;
        var pageLoaded = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        core.NavigationCompleted += (_, eventArgs) => pageLoaded.TrySetResult(eventArgs.IsSuccess);

        int acceptedMessages = 0;
        int rejectedMessages = 0;
        core.WebMessageReceived += (_, eventArgs) =>
        {
            if (!CanReadStatus(eventArgs.Source, eventArgs.WebMessageAsJson, session))
            {
                rejectedMessages++;
                return;
            }
            acceptedMessages++;
            core.PostWebMessageAsJson(JsonSerializer.Serialize(new { ok = true, session }));
        };

        core.Navigate(Page);
        if (!await pageLoaded.Task.WaitAsync(TimeSpan.FromSeconds(15)) || core.Source != Page)
            throw new InvalidOperationException("The synthetic document did not load.");
        string focus = await core.ExecuteScriptAsync("document.activeElement?.tagName");
        if (focus != "\"BUTTON\"") throw new InvalidOperationException("The probe button did not receive DOM focus.");
        await core.ExecuteScriptAsync("document.querySelector('button').click()");

        string status = "";
        for (int attempt = 0; attempt < 40; attempt++)
        {
            status = await core.ExecuteScriptAsync("document.querySelector('[role=status]').textContent");
            if (JsonSerializer.Deserialize<string>(status) == "Ponte disponível") break;
            await Task.Delay(50);
        }
        if (JsonSerializer.Deserialize<string>(status) != "Ponte disponível" ||
            acceptedMessages != 1 || rejectedMessages != 3 || allowedResources < 2)
            throw new InvalidOperationException("The expected bridge allow and deny results were not observed.");
        double roundTripMs = clock.Elapsed.TotalMilliseconds;
        string valid = JsonSerializer.Serialize(new { session, action = "read-probe-status" });
        if (CanReadStatus(OtherPage, valid, session) || CanReadStatus(Page, "null", session))
            throw new InvalidOperationException("Source or envelope validation failed.");
        core.Navigate(OtherPage);
        await blockedNavigation.Task.WaitAsync(TimeSpan.FromSeconds(4));

        using var host = Process.GetCurrentProcess();
        var processes = environment.GetProcessInfos()
            .Select(info => ReadProcess(info.ProcessId, info.Kind.ToString()))
            .ToArray();
        return new
        {
            runtime = environment.BrowserVersionString,
            windows = Environment.OSVersion.VersionString,
            profile = "fresh",
            fromHostEntryToRuntimeMs = Math.Round(runtimeStartedMs, 2),
            fromHostEntryToBridgeResponseMs = Math.Round(roundTripMs, 2),
            hostWorkingSetBytes = host.WorkingSet64,
            webViewProcesses = processes,
            acceptedMessages,
            rejectedMessages,
            originRejected = true,
            malformedRejected = true,
            blockedNavigation = true,
            allowedResources,
            rejectedResources,
            domFocus = true,
        };
    }

    private static bool CanReadStatus(string source, string json, string session)
    {
        if (source != Page || json.Length > 256) return false;
        try
        {
            using var document = JsonDocument.Parse(json);
            JsonElement root = document.RootElement;
            if (root.ValueKind != JsonValueKind.Object) return false;
            string? receivedSession = null;
            string? action = null;
            foreach (var property in root.EnumerateObject())
            {
                if (property.Value.ValueKind != JsonValueKind.String) return false;
                switch (property.Name)
                {
                    case "session" when receivedSession is null:
                        receivedSession = property.Value.GetString();
                        break;
                    case "action" when action is null:
                        action = property.Value.GetString();
                        break;
                    default:
                        return false;
                }
            }
            return receivedSession == session && action == "read-probe-status";
        }
        catch (JsonException)
        {
            return false;
        }
    }

    private static object ReadProcess(int processId, string kind)
    {
        try
        {
            using var process = Process.GetProcessById(processId);
            return new { kind, workingSetBytes = (long?)process.WorkingSet64 };
        }
        catch (Exception error) when (error is ArgumentException or InvalidOperationException)
        {
            return new { kind, workingSetBytes = (long?)null };
        }
    }
}
