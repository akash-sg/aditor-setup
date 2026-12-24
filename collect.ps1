$ErrorActionPreference='SilentlyContinue'; $ProgressPreference='SilentlyContinue'
$desk=[Environment]::GetFolderPath('Desktop'); $src="$desk\Aditor"; $zip="$desk\aditor-learnings.zip"
$t="$env:TEMP\aditor-learnings"; Remove-Item $t -Recurse -Force; New-Item -ItemType Directory -Force "$t\files","$t\chats","$t\stills" | Out-Null
Write-Host '1/4 Notes, lessons and build scripts'
$all=Get-ChildItem $src -Recurse -File | Where-Object { $_.FullName -notmatch '\\(node_modules|chrome[^\\]*|__pycache__|\.git)\\' }
$all | Select-Object @{n='File';e={$_.FullName.Substring($src.Length+1)}},Length,LastWriteTime | Export-Csv "$t\file-list.csv" -NoTypeInformation -Encoding UTF8
$all | Where-Object { $_.Extension -in '.md','.txt','.py','.html','.srt','.json' -and $_.Length -lt 1MB } | ForEach-Object { $d="$t\files\"+$_.FullName.Substring($src.Length+1); New-Item -ItemType Directory -Force (Split-Path $d) | Out-Null; Copy-Item -LiteralPath $_.FullName $d }
Write-Host '2/4 Aditor chats (other chats are left out)'
Get-ChildItem "$HOME\.gemini\antigravity*\brain\*\.system_generated\logs\transcript.jsonl" -Force | Where-Object { Select-String -LiteralPath $_.FullName -Pattern 'Aditor' -SimpleMatch -Quiet } | ForEach-Object { $p=$_.FullName -split '\\'; Copy-Item -LiteralPath $_.FullName ("$t\chats\"+$p[-6]+'_'+$p[-4]+'.jsonl') }
Write-Host '3/4 Small stills of the finished videos'
$n=0; $all | Where-Object { $_.Extension -eq '.mp4' -and $_.FullName -match '\\output\\' } | Sort-Object LastWriteTime -Descending | Select-Object -First 25 | ForEach-Object { $n++; ffmpeg -v error -y -i $_.FullName -vf 'fps=1/4,scale=240:-2,tile=8x6' -frames:v 1 -q:v 5 ("$t\stills\{0:00}_{1}.jpg" -f $n,$_.BaseName) }
Write-Host '4/4 Zip'
Remove-Item $zip -Force; Compress-Archive "$t\*" $zip -Force
if(Test-Path $zip){ Write-Host ("DONE: {0}  ({1:N1} MB, {2} chats, {3} stills)" -f $zip,((Get-Item $zip).Length/1MB),(Get-ChildItem "$t\chats").Count,(Get-ChildItem "$t\stills").Count); explorer.exe "/select,$zip" } else { Write-Host 'PROBLEM: zip was not made. Send a photo of this window.' }
