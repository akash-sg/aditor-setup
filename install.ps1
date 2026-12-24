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
    python -m pip install --quiet --default-timeout=120 --retries 10 pillow edge-tts yt-dlp
    if ($LASTEXITCODE) { $failed += 'Python packages (pillow, edge-tts, yt-dlp)' }
} else { $failed += 'Python' }

Show-Step 80 'Editing styles'
$home_ = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Aditor'
New-Item -ItemType Directory -Force "$home_\brand", "$home_\jobs", "$home_\reference", "$home_\output", "$home_\samples" | Out-Null
# always the newest styles; lessons.md is the editor's own and is never overwritten
try {
    $files = @{ 'STYLE.md' = 'AGENTS.md'; 'DETAILS.md' = 'DETAILS.md'; 'frames.py' = 'frames.py'; 'make.py' = 'make.py'; 'dashboard.html' = 'dashboard.html' }
    foreach ($f in $files.Keys) { Invoke-WebRequest "https://raw.githubusercontent.com/akash-sg/aditor-setup/main/$f" -OutFile "$home_\$($files[$f])" -UseBasicParsing -ErrorAction Stop }
    $link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Aditor Dashboard.lnk'))
    $link.TargetPath = "$home_\dashboard.html"; $link.Save()
} catch { $failed += 'Editing styles (check the internet and run again)' }
if (-not (Test-Path "$home_\lessons.md")) { Set-Content "$home_\lessons.md" '# Lessons from the editor''s corrections' -Encoding utf8 }

Show-Step 95 'Kannada font'
if (-not (Test-Path "$env:WINDIR\Fonts\NirmalaB.ttf") -and -not (Test-Path "$env:WINDIR\Fonts\Nirmala.ttc")) { $failed += 'Nirmala UI font (Windows Kannada supplemental fonts)' }

if ($failed) {
    Write-Host "Installation finished with problems. Not installed: $($failed -join ', ')"
} else {
    Show-Step 100 'Installation done'
    Write-Host "Ready. Open 'Aditor Dashboard' on the Desktop, fill in the story and paste the prompt in Antigravity (with the Aditor folder open)."
}
