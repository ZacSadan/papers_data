# Keeps Windows from sleeping as long as any node.exe process is running (no time limit).
# Uses SetThreadExecutionState (no power settings are changed; the request ends when this script exits).
# Exits after node.exe has been absent for $GraceMinutes in a row (the S5 wrapper briefly restarts node between attempts),
# or when data\p1\STOP_KEEPAWAKE exists.
param([int]$GraceMinutes = 15)
$sig = '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$k = Add-Type -MemberDefinition $sig -Name 'PowerNode' -Namespace 'Win32' -PassThru
$ES_CONTINUOUS = [uint32]'0x80000000'; $ES_SYSTEM_REQUIRED = [uint32]'0x00000001'
$stop = Join-Path $PSScriptRoot '..\data\p1\STOP_KEEPAWAKE'
$absent = 0
"keep-awake-node started $(Get-Date -Format s)"
while (-not (Test-Path $stop)) {
    if (Get-Process -Name node -ErrorAction SilentlyContinue) { $absent = 0 } else { $absent++ }
    if ($absent -ge $GraceMinutes) { break }
    [void]$k::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED)
    Start-Sleep -Seconds 60
}
[void]$k::SetThreadExecutionState($ES_CONTINUOUS)
"keep-awake-node stopped $(Get-Date -Format s) (node absent $absent min)"
