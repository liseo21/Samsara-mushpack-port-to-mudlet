# Background speech helper for the InfernoMOO soundpack in Mudlet.
# Mudlet starts it (32-bit PowerShell, no window) when "mud background"
# is on, and sends it game text, one line at a time. It speaks a line only
# while Mudlet isn't the window in front, through NVDA (with the 32-bit
# nvdaControllerClient32.dll beside it), or a Windows voice if NVDA isn't
# running. It ends when Mudlet closes.
$ErrorActionPreference = "Stop"
[Console]::InputEncoding = New-Object System.Text.UTF8Encoding $false

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$dll = Join-Path $here "nvdaControllerClient32.dll"

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class InfernoSpeak {
    [DllImport(@"$dll", CharSet = CharSet.Unicode)]
    public static extern int nvdaController_testIfRunning();
    [DllImport(@"$dll", CharSet = CharSet.Unicode)]
    public static extern int nvdaController_speakText(string text);
    [DllImport("user32.dll")]
    public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")]
    public static extern uint GetWindowThreadProcessId(IntPtr window, out uint processId);
    public static uint FrontProcess() {
        uint id;
        GetWindowThreadProcessId(GetForegroundWindow(), out id);
        return id;
    }
}
"@

# Mudlet started this helper, so Mudlet is its parent process.
$mudlet = [uint32](Get-CimInstance Win32_Process -Filter "ProcessId=$PID").ParentProcessId
$voice = $null

function Speak-Line([string]$text) {
    $nvda = $false
    try { $nvda = ([InfernoSpeak]::nvdaController_testIfRunning() -eq 0) } catch {}
    if ($nvda) {
        [void][InfernoSpeak]::nvdaController_speakText($text)
        return
    }
    if ($null -eq $script:voice) {
        Add-Type -AssemblyName System.Speech
        $script:voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
    }
    [void]$script:voice.SpeakAsync($text)
}

while ($null -ne ($line = [Console]::In.ReadLine())) {
    if ($line.Trim() -eq "") { continue }
    if ([InfernoSpeak]::FrontProcess() -eq $mudlet) { continue }
    try { Speak-Line $line } catch {}
}
