# Keeps Windows from sleeping while long experiment jobs run.
# Uses SetThreadExecutionState (no power settings are changed; the request ends when this script exits).
# Stops when data\p1\STOP_KEEPAWAKE exists, or after $MaxHours.
param([int]$MaxHours = 48)
$sig = '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$k = Add-Type -MemberDefinition $sig -Name 'Power' -Namespace 'Win32' -PassThru
$ES_CONTINUOUS = [uint32]'0x80000000'; $ES_SYSTEM_REQUIRED = [uint32]'0x00000001'
$stop = Join-Path $PSScriptRoot '..\data\p1\STOP_KEEPAWAKE'
$deadline = (Get-Date).AddHours($MaxHours)
"keep-awake started $(Get-Date -Format s), until $deadline or $stop exists"
while ((Get-Date) -lt $deadline -and -not (Test-Path $stop)) {
    [void]$k::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED)
    Start-Sleep -Seconds 60
}
[void]$k::SetThreadExecutionState($ES_CONTINUOUS)
"keep-awake stopped $(Get-Date -Format s)"
