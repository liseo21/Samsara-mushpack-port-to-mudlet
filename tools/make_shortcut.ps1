# Make a desktop shortcut that opens Mudlet straight into one profile.
#
# Usage:  powershell -ExecutionPolicy Bypass -File tools\make_shortcut.ps1
#         powershell -ExecutionPolicy Bypass -File tools\make_shortcut.ps1 -Profile Samsara
#
# It points at Mudlet's launcher (Mudlet_64_\Mudlet.exe), which always
# starts the newest installed Mudlet, so the shortcut keeps working after
# Mudlet updates. The launcher passes --profile on to Mudlet.

param(
    [Alias("Profile")][string]$MudletProfile = "Samsara",
    [string]$Name = ""
)

if ($Name -eq "") { $Name = "Mudlet $MudletProfile" }

$launcher = Join-Path $env:LOCALAPPDATA "Mudlet_64_\Mudlet.exe"
if (-not (Test-Path $launcher)) {
    Write-Output "Mudlet's launcher wasn't found at $launcher. Is Mudlet installed?"
    exit 1
}

$profileFolder = Join-Path $env:USERPROFILE ".config\mudlet\profiles\$MudletProfile"
if (-not (Test-Path $profileFolder)) {
    Write-Output "No Mudlet profile called $MudletProfile. Make it in Mudlet first."
    exit 1
}

$desktop = [Environment]::GetFolderPath("Desktop")
$path = Join-Path $desktop "$Name.lnk"
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut($path)
$link.TargetPath = $launcher
$link.Arguments = "--profile=$MudletProfile"
$link.WorkingDirectory = Split-Path $launcher
$link.Description = "Open Mudlet with the $MudletProfile profile"
$link.Save()
Write-Output "Made $path, opening Mudlet with the $MudletProfile profile."
