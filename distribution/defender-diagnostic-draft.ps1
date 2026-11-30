# Read-only diagnostic evidence; no policy changes, no release authorization.
$ErrorActionPreference='Stop'
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or $env:OS -ne 'Windows_NT') {throw 'Disposable hosted Windows runner required'}
$a=Get-Content -LiteralPath candidate-evidence/assurance.json -Raw | ConvertFrom-Json
if ($a.commit -cne $env:GITHUB_SHA -or $a.status -cne 'EVIDENCE_COLLECTED') {throw 'Wrong candidate evidence'}
$d=$a.defender
if ($d.status -ceq 'COMPLETED_NO_MATCHED_DETECTIONS') {Write-Host 'Ordinary scan completed; diagnostic not needed';return}
if ($d.status -cne 'INCONCLUSIVE' -or $d.matched_detection_count -ne 0 -or $d.antivirus_enabled -ne $true -or $d.definitions_fresh -ne $true -or @($d.runs).Count -ne 3 -or @($d.runs | Where-Object {$_.exit_code -ne 0 -or $_.outcome -notin @('SKIPPED','COMPLETED_NO_THREATS_REPORTED')}).Count -ne 0 -or @($d.runs | Where-Object {$_.outcome -eq 'SKIPPED'}).Count -lt 1) {throw 'Diagnostic not applicable; original failure remains blocked'}
$ErrorActionPreference='Stop'
$report=[ordered]@{commit=$env:GITHUB_SHA;status='NOT_TESTED';scope='Microsoft Defender on-demand diagnostic scan on Windows Server 2022; no execution of scanned files, no remediation or configuration changes, no client or stable certification';release_approved=$false}
$stage=@(Get-ChildItem -LiteralPath distribution/out -Directory)
if ($stage.Count -ne 1) {throw 'Expected one stage'}
$root=$stage[0].FullName
$before=Get-MpComputerStatus -ErrorAction Stop
if (-not $before.AntivirusEnabled -or -not $before.AMServiceEnabled) {throw 'Defender inactive; no changes permitted'}
$platform=Join-Path $env:ProgramData 'Microsoft\Windows Defender\Platform'
$cmd=Get-ChildItem -LiteralPath $platform -Directory -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | ForEach-Object {Join-Path $_.FullName 'MpCmdRun.exe'} | Where-Object {Test-Path -LiteralPath $_ -PathType Leaf} | Select-Object -First 1
if (-not $cmd) {$cmd=Join-Path $env:ProgramFiles 'Windows Defender\MpCmdRun.exe'}
$sig=Get-AuthenticodeSignature -LiteralPath $cmd
if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'Microsoft') {throw 'Trusted Microsoft executable required'}
$report.scanner_signature_verified=$true
$report.antivirus_enabled=$true
$report.ordinary_scan_status='INCONCLUSIVE'
New-Item -ItemType Directory -Path candidate-evidence/defender-diagnostic -Force | Out-Null
$setup=Join-Path $root 'Aeris-1.1.0rc1-Windows-x64-Setup.exe'
$portable=Join-Path $root 'Aeris-1.1.0rc1-Windows-x64-portable.zip'
$bundle=Join-Path $root 'dist\Aeris'
$inventory=@(Get-Content -LiteralPath candidate-evidence/artifact-inventory.json -Raw | ConvertFrom-Json)
$hashes=[ordered]@{}
foreach ($f in (@(Get-Item -LiteralPath $setup,$portable)+@(Get-ChildItem -LiteralPath $bundle -File -Recurse))) {
  $hashes[$f.FullName]=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
}
foreach ($p in @($setup,$portable)) {
  $entry=@($inventory | Where-Object {$_.name -ceq (Split-Path -Leaf $p)})
  if ($entry.Count -ne 1 -or $hashes[$p] -cne $entry[0].sha256) {throw 'Candidate inventory mismatch'}
}
$controlDir=Join-Path $env:RUNNER_TEMP 'AerisDefenderPositiveControl'
try {
  # Microsoft's documented custom-scan diagnostic option scans excluded
  # paths and archives, prints detections, and does not remediate.
  # No policies or protection settings are changed. No tested file is run.
  # EICAR is a standard inert antivirus test file, not executable malware.
  New-Item -ItemType Directory -Path $controlDir | Out-Null
  $control=Join-Path $controlDir 'eicar-test.txt'
  $testString='X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*'
  [IO.File]::WriteAllBytes($control,[Text.Encoding]::ASCII.GetBytes($testString))
  if ((Get-Item -LiteralPath $control).Length -ne 68) {throw 'Invalid standard EICAR test file'}
  & $cmd -Scan -ScanType 3 -File $control -DisableRemediation 2>&1 | Tee-Object -FilePath candidate-evidence/defender-diagnostic/positive-control.log
  $controlCode=$LASTEXITCODE
  $report.control_exit=$controlCode
  $controlLog=Get-Content -LiteralPath candidate-evidence/defender-diagnostic/positive-control.log -Raw
  if ($controlCode -ne 2 -or $controlLog -notmatch '(?i)(Virus:DOS/EICAR|EICAR_Test_File|EICAR-Test-File|EICAR_Test)') {throw 'Positive control did not establish actual detection; no clean result can be claimed'}
  $report.positive_control='PASS'
  Remove-Item -LiteralPath $control -Force
  foreach ($target in @(@{label='setup';path=$setup},@{label='portable';path=$portable},@{label='extracted';path=$bundle})) {
    & $cmd -Scan -ScanType 3 -File $target.path -DisableRemediation 2>&1 | Tee-Object -FilePath "candidate-evidence/defender-diagnostic/$($target.label).log"
    $code=$LASTEXITCODE
    $report[$target.label+'_exit']=$code
    if ($code -ne 0) {throw "Defender diagnostic returned $code for $($target.label); review output"}
    $log=Get-Content -LiteralPath "candidate-evidence/defender-diagnostic/$($target.label).log" -Raw
    if ($log -match '(?i)\b(?:skipped|not scanned|excluded)\b' -or $log -notmatch '(?i)scan finished|scan completed' -or $log -match '(?i)(Threat\s*:\s*(?!None\b)\S+|ThreatName\s*[:=]|Virus:|Trojan:|PUA:|HackTool:|Ransom:|0x[89a-f][0-9a-f]{7})') {throw "Ambiguous diagnostic output: $($target.label)"}
  }
  foreach ($p in $hashes.Keys) {
    if (-not (Test-Path -LiteralPath $p -PathType Leaf) -or (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() -cne $hashes[$p]) {throw 'Scan target changed'}
  }
  if (@(Get-ChildItem -LiteralPath $bundle -File -Recurse).Count -ne ($hashes.Count-2)) {throw 'Bundle inventory changed'}
  $report.package_hashes=[ordered]@{setup=$hashes[$setup];portable=$hashes[$portable]}
  $report.post_scan_integrity='PASS'
  $after=Get-MpComputerStatus
  if (-not $after.AntivirusEnabled -or $after.AntivirusSignatureLastUpdated -lt (Get-Date).AddHours(-24)) {throw 'Definitions freshness or engine state changed'}
  $report.status='DIAGNOSTIC_SCAN_COMPLETED_REVIEW_REQUIRED'
  $report.signature_version=$after.AntivirusSignatureVersion
  $report.signature_utc=$after.AntivirusSignatureLastUpdated.ToUniversalTime().ToString('o')
  $age=([DateTime]::UtcNow-$after.AntivirusSignatureLastUpdated.ToUniversalTime()).TotalSeconds
  if ($age -lt 0 -or $age -gt 86400) {throw 'Invalid definition age'}
  $report.definition_age_seconds=[math]::Round($age)
  $report.definitions_fresh=$true
  $report.antivirus_enabled=[bool]($after.AntivirusEnabled -and $after.AMServiceEnabled)
  if (-not $report.antivirus_enabled) {throw 'Defender inactive'}
  $report.engine=$after.AMEngineVersion
  $report.real_time=$after.RealTimeProtectionEnabled
  $report.bundle_manifest_count=$hashes.Count-2
} catch {$report.status='BLOCKED_OR_INCOMPLETE';$report.error=$_.Exception.Message;throw}
finally {
  if (Test-Path -LiteralPath $controlDir) {Remove-Item -LiteralPath $controlDir -Recurse -Force -ErrorAction SilentlyContinue}
  $report|ConvertTo-Json|Set-Content candidate-evidence/defender-diagnostic/scan-status.json
}
