# Minimal Windows GUI automation helper for driving the user's running Blender (screen capture, focus, mouse, keyboard).
# usage: powershell -NoProfile -File win_ui.ps1 -Action focus|shot|click|rclick|dclick|move|key|type|scroll|rect [-X n -Y n] [-Text s] [-Out path] [-Amount n]
param([string]$Action, [int]$X = 0, [int]$Y = 0, [string]$Text = "", [string]$Out = "", [int]$Amount = 0, [string]$Proc = "blender")
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W {
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, int d, UIntPtr e);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
}
"@
[void][W]::SetProcessDPIAware()
$p = Get-Process -Name $Proc -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
function Rect { $r = New-Object W+RECT; [void][W]::GetWindowRect($p.MainWindowHandle, [ref]$r); $r }
# Input guard: never send mouse or keys unless a window of the target process is in the foreground (a stray click or
# keystroke would otherwise land in whatever app is on top).
function ForegroundPid { $h = [W]::GetForegroundWindow(); [uint32]$id = 0; [void][W]::GetWindowThreadProcessId($h, [ref]$id); $id }
function FocusTarget {
  if ([W]::IsIconic($p.MainWindowHandle)) { [void][W]::ShowWindow($p.MainWindowHandle, 9) }
  [W]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [W]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)   # tap Alt so Windows allows the focus change
  [void][W]::SetForegroundWindow($p.MainWindowHandle); Start-Sleep -Milliseconds 250
}
function AssertForeground {
  if ((ForegroundPid) -ne $p.Id) { FocusTarget }
  $id = ForegroundPid
  if ($id -ne $p.Id) { $f = Get-Process -Id $id -ErrorAction SilentlyContinue; throw "REFUSED: foreground window belongs to '$($f.ProcessName)' (pid $id), not '$Proc' (pid $($p.Id)); run -Action focus first" }
}
function Click($btn, $n) {
  AssertForeground
  [void][W]::SetCursorPos($X, $Y); Start-Sleep -Milliseconds 80
  $down, $up = if ($btn -eq 'right') { 0x0008, 0x0010 } else { 0x0002, 0x0004 }
  for ($i = 0; $i -lt $n; $i++) { [W]::mouse_event($down, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 40; [W]::mouse_event($up, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 70 }
}
switch ($Action) {
  "rect"  { $r = Rect; "window rect: L=$($r.L) T=$($r.T) R=$($r.R) B=$($r.B)  size=$($r.R-$r.L)x$($r.B-$r.T)  title='$($p.MainWindowTitle)'"; $s = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; "primary screen: $($s.Width)x$($s.Height)" }
  "focus" { FocusTarget; "focused: $($p.MainWindowTitle)" }
  "shot"  {
    FocusTarget   # CopyFromScreen captures whatever is on top, so bring the target forward first
    $r = Rect; $w = $r.R - $r.L; $h = $r.B - $r.T
    $bmp = New-Object System.Drawing.Bitmap $w, $h
    $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($r.L, $r.T, 0, 0, $bmp.Size)
    $bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose()
    "saved $Out  (window origin $($r.L),$($r.T); size ${w}x${h})" }
  "click" { Click 'left' 1; "clicked $X,$Y" }
  "dclick" { Click 'left' 2; "double-clicked $X,$Y" }
  "rclick" { Click 'right' 1; "right-clicked $X,$Y" }
  "move"  { [void][W]::SetCursorPos($X, $Y); "moved $X,$Y" }
  "fg"    { $id = ForegroundPid; $f = Get-Process -Id $id -ErrorAction SilentlyContinue; "foreground: $($f.ProcessName) pid $id  (target '$Proc' pid $($p.Id))" }
  "key"   { AssertForeground; [System.Windows.Forms.SendKeys]::SendWait($Text); "keys sent: $Text" }
  "type"  { AssertForeground; [System.Windows.Forms.SendKeys]::SendWait($Text); "typed: $Text" }
  "text"  { AssertForeground   # literal text: SendKeys metacharacters are escaped, so code with ( ) { } + ^ % ~ [ ] types verbatim
            $esc = [regex]::Replace($Text, '[+^%~(){}\[\]]', { param($m) '{' + $m.Value + '}' })
            [System.Windows.Forms.SendKeys]::SendWait($esc); "typed literal: $Text" }
  "scroll" { AssertForeground; [void][W]::SetCursorPos($X, $Y); Start-Sleep -Milliseconds 60; [W]::mouse_event(0x0800, 0, 0, $Amount, [UIntPtr]::Zero); "scrolled $Amount at $X,$Y" }
}
