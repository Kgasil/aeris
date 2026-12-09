# Evidence only. Never disable protection, add exclusions, sign or publish.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Stage,[Parameter(Mandatory=$true)][string]$Evidence)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_ENVIRONMENT -ne 'github-hosted' -or $env:OS -ne 'Windows_NT') { throw 'Hosted Windows runner required' }
$stagePath=(Resolve-Path -LiteralPath $Stage).Path
$e=(Resolve-Path -LiteralPath $Evidence).Path
$bundle=Join-Path $stagePath 'dist\Aeris'
$exe=Join-Path $bundle 'Aeris.exe'
$setup=Join-Path $stagePath 'Aeris-3.0.0rc1-Windows-x64-Setup.exe'
$portable=Join-Path $stagePath 'Aeris-3.0.0rc1-Windows-x64-portable.zip'
$report=[ordered]@{commit=$env:GITHUB_SHA;utc=[DateTime]::UtcNow.ToString('o');scope='Hosted runner; evidence only, not certification';release_approved=$false}
function Save-Report { $report | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $e 'assurance.json') -Encoding utf8 }
try {
    $files=@(Get-ChildItem -LiteralPath $bundle -File -Recurse -Force)
    if ($files.Count -lt 1 -or $files.Count -gt 1000) { throw 'Unexpected bundle inventory size' }
    $inventory=@(foreach ($f in $files) {
        if ($f.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Unexpected reparse point' }
        $entry=[ordered]@{path=[IO.Path]::GetRelativePath($bundle,$f.FullName);bytes=$f.Length;sha256=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
        if ($f.Extension -in @('.exe','.dll','.pyd')) {
            $entry['file_version']=$f.VersionInfo.FileVersion
            $entry['authenticode']=(Get-AuthenticodeSignature -LiteralPath $f.FullName).Status.ToString()
        }
        [pscustomobject]$entry
    })
    $inventory | ConvertTo-Json -AsArray -Depth 5 | Set-Content -LiteralPath (Join-Path $e 'distributed-files.json') -Encoding utf8
    $notices=@($inventory | Where-Object { $_.path -like 'NOTICES\*' -or $_.path -eq 'PYTHON-LICENSE.txt' })
    if ($notices.Count -lt 13) { throw 'Incomplete collected notice inventory' }
    $notices | ConvertTo-Json -AsArray -Depth 5 | Set-Content -LiteralPath (Join-Path $e 'license-inventory.json') -Encoding utf8
    $report['inventory_files']=$files.Count
    $report['notice_files']=$notices.Count
    $report['installer_authenticode']=(Get-AuthenticodeSignature -LiteralPath $setup).Status.ToString()
    $report['license_status']='INVENTORY_ONLY_REVIEW_PENDING'
    $hashes=@{}
    foreach ($p in @($setup,$portable)) {
        $hashes[$p]=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()
    }
    $scan=[ordered]@{status='INCONCLUSIVE';scope='Fresh candidate bundle and packages only';runs=@()}
    $scan['candidate_package_hashes']=[ordered]@{setup=$hashes[$setup];portable=$hashes[$portable]}
    try {
        $status=Get-MpComputerStatus -ErrorAction Stop
        $scan['antivirus_enabled']=[bool]$status.AntivirusEnabled
        $scan['engine_version']=$status.AMEngineVersion
        $scan['signature_version']=$status.AntivirusSignatureVersion
        $scan['signature_last_updated']=$status.AntivirusSignatureLastUpdated
        if (-not $status.AntivirusEnabled -or -not $status.AMServiceEnabled) { throw 'Defender inactive; no settings changed' }
        $scan['signature_before_update']=$status.AntivirusSignatureVersion
        Update-MpSignature -ErrorAction Stop | Out-Null
        $status=Get-MpComputerStatus -ErrorAction Stop
        if (-not $status.AntivirusEnabled -or -not $status.AMServiceEnabled) { throw 'Defender inactive after update' }
        $scan['engine_version']=$status.AMEngineVersion
        $scan['signature_version']=$status.AntivirusSignatureVersion
        $scan['signature_last_updated']=$status.AntivirusSignatureLastUpdated
        if (-not $status.AntivirusSignatureLastUpdated) { throw 'Defender definition timestamp missing' }
        $age=([DateTime]::UtcNow-([DateTime]$status.AntivirusSignatureLastUpdated).ToUniversalTime()).TotalSeconds
        $scan['definition_age_seconds']=[math]::Round($age)
        if ($age -lt 0 -or $age -gt 86400) { throw 'Defender definitions not within 24 hours; scan blocked' }
        $scan['definitions_fresh']=$true
        $platform=Join-Path $env:ProgramData 'Microsoft\Windows Defender\Platform'
        $cmd=$null
        if (Test-Path -LiteralPath $platform) {
            $cmd=Get-ChildItem -LiteralPath $platform -Directory | Sort-Object LastWriteTime -Descending | ForEach-Object { Join-Path $_.FullName 'MpCmdRun.exe' } | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
        }
        if (-not $cmd) { $cmd=Join-Path $env:ProgramFiles 'Windows Defender\MpCmdRun.exe' }
        if (-not (Test-Path -LiteralPath $cmd -PathType Leaf) -or (Get-AuthenticodeSignature -LiteralPath $cmd).Status -ne 'Valid') { throw 'Trusted Defender command unavailable' }
        # Read-only diagnostics for these exact three targets. Never change exclusions.
        # Capture only target-specific output; do not enumerate host-wide policies.
        $scan['exclusion_checks']=@()
        $diagnosticIndex=0
        foreach ($target in @($setup,$portable,$bundle)) {
            $diagnosticIndex++
            $entry=[ordered]@{target=(Split-Path -Leaf $target);status='UNAVAILABLE';exit_code=$null}
            try {
                $check=Start-Process -FilePath $cmd -ArgumentList @('-CheckExclusion','-Path',('"' + $target + '"')) -RedirectStandardOutput (Join-Path $e "defender-exclusion-$diagnosticIndex.log") -RedirectStandardError (Join-Path $e "defender-exclusion-$diagnosticIndex-error.log") -PassThru
                if ($check.WaitForExit(30000)) {
                    $entry.exit_code=$check.ExitCode
                    $entry.status='RECORDED_NOT_A_SCAN'
                } else {
                    $entry.status='TIMEOUT'
                }
            } catch { $entry['error']='Target-specific exclusion check unavailable' }
            $scan.exclusion_checks+=@([pscustomobject]$entry)
        }
        $i=0
        foreach ($target in @($setup,$portable,$bundle)) {
            $i++
            $p=Start-Process -FilePath $cmd -ArgumentList @('-Scan','-ScanType','3','-File',('"' + $target + '"')) -RedirectStandardOutput (Join-Path $e "defender-$i.log") -RedirectStandardError (Join-Path $e "defender-$i-error.log") -PassThru
            if (-not $p.WaitForExit(180000)) { throw 'Defender scan timed out; no clearance' }
            $stdout=Get-Content -LiteralPath (Join-Path $e "defender-$i.log") -Raw
            $stderr=Get-Content -LiteralPath (Join-Path $e "defender-$i-error.log") -Raw
            # Exit zero is insufficient: Defender may report that a target was skipped.
            # Only an explicit no-threat result for the exact target counts as completed.
            $expected='Scanning ' + $target + ' found no threats.'
            $outcome='INCONCLUSIVE'
            if ($p.ExitCode -ne 0) { $outcome='NONZERO_EXIT' }
            elseif ($stdout -match '(?im)\b(?:skipped|not scanned|excluded)\b') { $outcome='SKIPPED' }
            elseif ([string]::IsNullOrWhiteSpace($stderr) -and @($stdout -split '\r?\n' | Where-Object { $_.Trim() -ceq $expected }).Count -eq 1) { $outcome='COMPLETED_NO_THREATS_REPORTED' }
            $scan.runs+=@([pscustomobject]@{target=(Split-Path -Leaf $target);exit_code=$p.ExitCode;outcome=$outcome})
            if ($p.ExitCode -ne 0) { throw 'Defender scan returned nonzero; review required' }
        }
        $detections=@(Get-MpThreatDetection -ErrorAction Stop | Where-Object { @($_.Resources | Where-Object { $_ -and $_.IndexOf($stagePath,[StringComparison]::OrdinalIgnoreCase) -ge 0 }).Count -gt 0 })
        $scan['matched_detection_count']=$detections.Count
        if ($detections.Count -gt 0) { $scan.status='DETECTIONS_FOUND' }
        elseif ($scan.runs.Count -eq 3 -and @($scan.runs | Where-Object { $_.outcome -ne 'COMPLETED_NO_THREATS_REPORTED' }).Count -eq 0) { $scan.status='COMPLETED_NO_MATCHED_DETECTIONS' }
        else { $scan.status='INCONCLUSIVE'; $scan['reason']='At least one target was skipped or lacked explicit scan completion.' }
    } catch { $scan['error']=$_.Exception.Message }
    $report['defender']=$scan
    foreach ($p in $hashes.Keys) {
        if (-not (Test-Path -LiteralPath $p -PathType Leaf) -or
            (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() -cne $hashes[$p]) {
            throw 'Candidate package changed during scan'
        }
    }
    $currentFiles=@(Get-ChildItem -LiteralPath $bundle -File -Recurse -Force)
    if ($currentFiles.Count -ne $inventory.Count) { throw 'Bundle file count changed during scan' }
    foreach ($entry in $inventory) {
        $path=Join-Path $bundle $entry.path
        $file=Get-Item -LiteralPath $path -Force
        if ($file.PSIsContainer -or
            ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
            $file.Length -ne $entry.bytes -or
            (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -cne $entry.sha256) {
            throw 'Bundle file changed during scan'
        }
    }
    $scan['post_scan_integrity']='PASS'
    if ($scan.status -eq 'DETECTIONS_FOUND') { throw 'Candidate detection requires review' }
    # Measure existing packaged smoke test, not end-user startup or AI latency.
    $measurements=@()
    foreach ($i in 1..3) {
        $timer=[Diagnostics.Stopwatch]::StartNew()
        $p=Start-Process -FilePath $exe -ArgumentList '--self-test-full' -WorkingDirectory $bundle -PassThru
        if (-not $p.WaitForExit(90000)) { $p.Kill(); throw 'Timed packaged smoke test timed out' }
        $timer.Stop()
        $measurements+=@([pscustomobject]@{round=$i;elapsed_ms=$timer.ElapsedMilliseconds;exit_code=$p.ExitCode})
        $report['packaged_smoke_measurements']=$measurements
        if ($p.ExitCode -ne 0) { throw 'Timed packaged smoke test failed' }
    }
    $report['status']='EVIDENCE_COLLECTED'
} catch { $report['status']='FAILED';$report['error']=$_.Exception.Message;throw }
finally { Save-Report }
