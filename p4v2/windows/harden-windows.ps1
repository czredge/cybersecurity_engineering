<#
.SYNOPSIS
  LAB ONLY. Hardens a Windows 10/11 or Server 2022 lab VM (W1-W7). Run as Administrator in an elevated PowerShell.
  Take a snapshot first. Not run in the video: it was syntax-checked with PSScriptAnalyzer on PowerShell 7.4.
#>
[CmdletBinding(SupportsShouldProcess)]
param()
$ErrorActionPreference = 'Stop'

if ($PSCmdlet.ShouldProcess('Microsoft Defender', 'W1 real-time protection on; update signatures')) {
    Set-MpPreference -DisableRealtimeMonitoring $false
    Update-MpSignature
}

# W2 attack surface reduction rules: start in AuditMode, review the events, then switch to Enabled (block)
$asr = @(
    'd3e037e1-3eb8-44c8-a917-57927947596d'   # Block JavaScript or VBScript from launching downloaded executable content
    'be9ba2d9-53ea-4cdc-84e5-9b1eeee46550'   # Block executable content from email client and webmail
)
if ($PSCmdlet.ShouldProcess('ASR rules', 'W2 AuditMode')) {
    Add-MpPreference -AttackSurfaceReductionRules_Ids $asr -AttackSurfaceReductionRules_Actions ($asr | ForEach-Object { 'AuditMode' })
}

if ($PSCmdlet.ShouldProcess('Windows Firewall', 'W3 all profiles on, inbound blocked by default')) {
    Set-NetFirewallProfile -Profile Domain, Private, Public -Enabled True -DefaultInboundAction Block -DefaultOutboundAction Allow
}

if ($PSCmdlet.ShouldProcess('SMB server', 'W4 disable SMBv1')) {
    Set-SmbServerConfiguration -EnableSMB1Protocol $false -Force
}

if ($PSCmdlet.ShouldProcess('Windows Script Host', 'W5 disable (stops .js/.vbs attachments running, P3-V9 step 3)')) {
    $wsh = 'HKLM:\SOFTWARE\Microsoft\Windows Script Host\Settings'
    if (-not (Test-Path $wsh)) { New-Item -Path $wsh -Force | Out-Null }
    Set-ItemProperty -Path $wsh -Name Enabled -Value 0 -Type DWord
}

if ($PSCmdlet.ShouldProcess('Audit policy', 'W6 process creation with command lines')) {
    auditpol.exe /set /subcategory:"Process Creation" /success:enable | Out-Null
    $audit = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit'
    if (-not (Test-Path $audit)) { New-Item -Path $audit -Force | Out-Null }
    Set-ItemProperty -Path $audit -Name ProcessCreationIncludeCmdLine_Enabled -Value 1 -Type DWord
}

if ($PSCmdlet.ShouldProcess('PowerShell', 'W7 script block logging')) {
    $sbl = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging'
    if (-not (Test-Path $sbl)) { New-Item -Path $sbl -Force | Out-Null }
    Set-ItemProperty -Path $sbl -Name EnableScriptBlockLogging -Value 1 -Type DWord
}
Write-Output 'W1-W7 applied. Now run check-windows.ps1.'
