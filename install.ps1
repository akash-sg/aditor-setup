# Installs the tools used to edit the K Live videos. Safe to run again.
$ProgressPreference = 'SilentlyContinue'
$failed = @()

function Show-Step($percent, $text) {
    $bar = ('#' * [int]($percent / 5)).PadRight(20, '.')
    Write-Host "Installation [$bar] $percent% - $text"
}
function Update-Path {
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}
function Install-App($id) {
    winget install --id $id --exact --accept-source-agreements --accept-package-agreements
    Update-Path
}

Show-Step 5 'FFmpeg (video cutting and export)'
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Install-App Gyan.FFmpeg }
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { $failed += 'FFmpeg' }

Show-Step 25 'Google Chrome (draws the Kannada text)'
$chrome = "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
if (-not (Test-Path $chrome)) { Install-App Google.Chrome }
if (-not (Test-Path $chrome)) { $failed += 'Google Chrome' }

Show-Step 45 'Python'
# Windows ships a fake "python" that only opens the Store, so ask it to run
function Test-Python { try { python --version 2>$null | Out-Null; $LASTEXITCODE -eq 0 } catch { $false } }
if (-not (Test-Python)) { Install-App Python.Python.3.12 }

Show-Step 65 'Picture and voice-over packages'
if (Test-Python) {
    python -m pip install --quiet --default-timeout=120 --retries 10 pillow edge-tts
    if ($LASTEXITCODE) { $failed += 'Python packages (pillow, edge-tts)' }
} else { $failed += 'Python' }

Show-Step 80 'Antigravity CLI'
if (-not (Get-Command agy -ErrorAction SilentlyContinue)) {
    # Google's official installer
    Invoke-RestMethod https://antigravity.google/cli/install.ps1 | Invoke-Expression
    Update-Path
}
if (-not (Get-Command agy -ErrorAction SilentlyContinue) -and -not (Test-Path "$env:LOCALAPPDATA\agy\bin\agy.exe")) { $failed += 'Antigravity CLI' }

Show-Step 95 'Kannada font'
if (-not (Test-Path "$env:WINDIR\Fonts\NirmalaB.ttf") -and -not (Test-Path "$env:WINDIR\Fonts\Nirmala.ttc")) { $failed += 'Nirmala UI font (Windows Kannada supplemental fonts)' }

if ($failed) {
    Write-Host "Installation finished with problems. Not installed: $($failed -join ', ')"
} else {
    Show-Step 100 'Installation done'
    Write-Host 'Last step, once: open a new PowerShell window, type  agy  and sign in with Google.'
}
