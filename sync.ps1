# Sets up Syncthing for the shared Aditor folder. Safe to run again.
# ADITOR_OWNER = the other computer's Syncthing device ID (optional). ADITOR_SHARE = folder to share (optional).
$share = if ($env:ADITOR_SHARE) { $env:ADITOR_SHARE } else { Join-Path ([Environment]::GetFolderPath('Desktop')) 'Aditor\share' }
New-Item -ItemType Directory -Force "$share\from-editor", "$share\from-owner" | Out-Null

function Find-Syncthing {
    $c = Get-Command syncthing -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Syncthing.Syncthing*" -Recurse -Filter syncthing.exe -ErrorAction SilentlyContinue | Select-Object -Last 1).FullName
}
$exe = Find-Syncthing
if (-not $exe) {
    winget install --id Syncthing.Syncthing --exact --accept-source-agreements --accept-package-agreements
    $exe = Find-Syncthing
}
if (-not $exe) { throw 'Syncthing could not be installed' }

# start now, and at every sign-in
$run = 'serve --no-browser --no-console'
$link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Startup')) 'Syncthing.lnk'))
$link.TargetPath = $exe; $link.Arguments = $run; $link.WindowStyle = 7; $link.Save()
if (-not (Get-Process syncthing -ErrorAction SilentlyContinue)) { Start-Process $exe $run -WindowStyle Hidden }

$me = $null
foreach ($i in 1..60) {
    $me = try { (& $exe cli show system 2>$null | ConvertFrom-Json).myID } catch { $null }
    if ($me) { break }
    Start-Sleep 2
}
if (-not $me) { throw 'Syncthing did not start' }

if ((& $exe cli config folders list) -notcontains 'aditor-share') {
    & $exe cli config folders add --id aditor-share --label Aditor-share --path $share
}
if ($env:ADITOR_OWNER) {
    if ((& $exe cli config devices list) -notcontains $env:ADITOR_OWNER) { & $exe cli config devices add --device-id $env:ADITOR_OWNER }
    & $exe cli config folders aditor-share devices add --device-id $env:ADITOR_OWNER
}
Write-Host "Shared folder: $share"
Write-Host "MY SYNC ID: $me"
