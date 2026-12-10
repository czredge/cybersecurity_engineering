<#
.SYNOPSIS
  LAB ONLY. Checks W1-W7 plus recent patching on a Windows lab VM by reading effective state. Run as Administrator.
  Not run in the video: syntax-checked with PSScriptAnalyzer on PowerShell 7.4.
#>
$results = [System.Collections.Generic.List[object]]::new()
function Add-Check([string]$Name, [bool]$Ok, [string]$Evidence) {
    $results.Add([pscustomobject]@{ Result = $(if ($Ok) { 'PASS' } else { 'FAIL' }); Check = $Name; Evidence = $Evidence })
}

$mp = Get-MpComputerStatus
Add-Check 'W1 Defender real-time on, signatures < 2 days' ($mp.RealTimeProtectionEnabled -and $mp.AntivirusSignatureAge -lt 2) "realtime=$($mp.RealTimeProtectionEnabled) age=$($mp.AntivirusSignatureAge)d"

$pref = Get-MpPreference
$want = 'd3e037e1-3eb8-44c8-a917-57927947596d', 'be9ba2d9-53ea-4cdc-84e5-9b1eeee46550'
$ids = @($pref.AttackSurfaceReductionRules_Ids | ForEach-Object { $_.ToLower() })
$missing = @($want | Where-Object { $_ -notin $ids })
Add-Check 'W2 ASR rules configured (audit or block)' ($missing.Count -eq 0) "missing: $($missing -join ', ')"

$fw = Get-NetFirewallProfile
$bad = @($fw | Where-Object { -not $_.Enabled -or $_.DefaultInboundAction -ne 'Block' } | ForEach-Object Name)
Add-Check 'W3 firewall on, inbound blocked (all profiles)' ($bad.Count -eq 0) "not compliant: $($bad -join ', ')"

$smb1 = (Get-SmbServerConfiguration).EnableSMB1Protocol
Add-Check 'W4 SMBv1 disabled' (-not $smb1) "EnableSMB1Protocol=$smb1"

$wsh = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows Script Host\Settings' -ErrorAction SilentlyContinue).Enabled
Add-Check 'W5 Windows Script Host disabled' ($wsh -eq 0) "Enabled=$wsh"

$cmd = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit' -ErrorAction SilentlyContinue).ProcessCreationIncludeCmdLine_Enabled
$pc = (auditpol.exe /get /subcategory:"Process Creation") -join ' '
Add-Check 'W6 process creation audited, with command line' (($pc -match 'Success') -and $cmd -eq 1) "cmdline=$cmd"

$sbl = (Get-ItemProperty 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging' -ErrorAction SilentlyContinue).EnableScriptBlockLogging
Add-Check 'W7 PowerShell script block logging' ($sbl -eq 1) "EnableScriptBlockLogging=$sbl"

$last = Get-HotFix | Where-Object InstalledOn | Sort-Object InstalledOn -Descending | Select-Object -First 1
$days = if ($last) { ((Get-Date) - $last.InstalledOn).Days } else { 9999 }
Add-Check 'W8 an update installed in the last 35 days' ($days -le 35) "last=$($last.HotFixID) $days days ago"

$results | Format-Table -AutoSize
$fail = @($results | Where-Object Result -eq 'FAIL').Count
Write-Output "$($results.Count - $fail) passed, $fail failed"
