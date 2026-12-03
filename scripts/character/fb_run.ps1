# Client for fb_bridge.py: run Python inside the user's running Blender and print what it returns.
# usage: powershell -NoProfile -File fb_run.ps1 -Code 'print(bpy.data.filepath)'   |   -File script.py   |   -Status
param([string]$Code = "", [string]$File = "", [int]$TimeoutSec = 60, [switch]$Status)
$dir = "D:\shyammohan-dev\assets\character\facebuilder\output\_bridge"
if ($Status) {
  $alive = Join-Path $dir "alive.txt"
  if (-not (Test-Path $alive)) { "bridge: NOT STARTED (no alive.txt)"; exit 1 }
  $age = [int]((Get-Date) - (Get-Item $alive).LastWriteTime).TotalSeconds
  "bridge heartbeat $age s ago: $(Get-Content $alive -Raw)"; if ($age -gt 10) { "bridge: STALE" ; exit 1 } else { exit 0 }
}
New-Item -ItemType Directory -Force $dir | Out-Null
$out = Join-Path $dir "out.txt"; $cmd = Join-Path $dir "cmd.py"
Remove-Item $out -ErrorAction SilentlyContinue
$src = if ($File) { Get-Content $File -Raw } else { $Code }
[System.IO.File]::WriteAllText("$cmd.tmp", $src, (New-Object System.Text.UTF8Encoding $false))
Move-Item "$cmd.tmp" $cmd -Force
$deadline = (Get-Date).AddSeconds($TimeoutSec)
while ((Get-Date) -lt $deadline) {
  if (Test-Path $out) { Start-Sleep -Milliseconds 100; Get-Content $out -Raw -Encoding UTF8; exit 0 }
  Start-Sleep -Milliseconds 200
}
"TIMEOUT after $TimeoutSec s: Blender did not answer (bridge not running, or Blender is busy/modal)"; exit 2
