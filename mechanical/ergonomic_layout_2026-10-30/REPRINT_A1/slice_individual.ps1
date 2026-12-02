# Slice each exact replacement mesh flat, using the stacked job's quality/material profiles.
param([string]$StartAt='',[switch]$SmallBatch)
$ErrorActionPreference='Stop'
$jobRoot=$PSScriptRoot
$manifest=Get-Content -LiteralPath (Join-Path $jobRoot 'manifest.json') -Raw | ConvertFrom-Json
$individualRoot=Join-Path $jobRoot 'INDIVIDUAL'
$workRoot=Join-Path $individualRoot 'work'
New-Item -ItemType Directory -Path $individualRoot -Force | Out-Null
New-Item -ItemType Directory -Path $workRoot -Force | Out-Null
$results=@()
$reportName=if ($SmallBatch) {'review/small-batch-slice.json'} else {'review/individual-slices.json'}
if ($StartAt) { $results=@(Get-Content -LiteralPath (Join-Path $jobRoot $reportName) -Raw -Encoding utf8 | ConvertFrom-Json) }
$active= -not [bool]$StartAt
$jobParts=if ($SmallBatch) {@([PSCustomObject]@{name='small_parts'})} else {$manifest.files}
foreach ($part in $jobParts) {
    if ($part.name -eq $StartAt) { $active=$true }
    if (-not $active) { continue }
    $partWork=Join-Path $workRoot $part.name
    New-Item -ItemType Directory -Path $partWork -Force | Out-Null
    $args=@(
      '--load-settings',('"'+(Join-Path $jobRoot 'presets/printer.json')+';'+(Join-Path $jobRoot 'presets/process.json')+'"'),
      '--load-filaments',('"'+(Join-Path $jobRoot 'presets/PLA.json')+';'+(Join-Path $jobRoot 'presets/PETG_interface.json')+'"'),
      '--curr-bed-type','"Textured PEI Plate"','--arrange','0','--slice','0','--debug','1',
      '--outputdir',('"'+$partWork+'"'),'--export-3mf','sliced.3mf',
      ('"'+(Join-Path $partWork 'source.3mf')+'"'))
    $resultFile=Join-Path $partWork 'result.json'
    $success=$false
    foreach ($attempt in 1..3) {
        $started=[DateTime]::UtcNow
        $process=Start-Process -FilePath 'D:/Bambu Studio/bambu-studio.exe' -ArgumentList $args -WorkingDirectory $partWork -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput (Join-Path $partWork 'stdout.log') -RedirectStandardError (Join-Path $partWork 'stderr.log')
        if ($process.ExitCode -eq 0 -and (Test-Path -LiteralPath $resultFile) -and (Get-Item -LiteralPath $resultFile).LastWriteTimeUtc -ge $started.AddSeconds(-2)) { $success=$true; break }
        Start-Sleep -Seconds 1
    }
    if (-not $success) { throw ('Slice failed after retries: '+$part.name+'; exit '+$process.ExitCode+'; see '+$partWork) }
    if ((Get-Item -LiteralPath $resultFile).LastWriteTimeUtc -lt $started.AddSeconds(-2)) { throw 'Stale individual slice result' }
    $result=Get-Content -LiteralPath $resultFile -Raw | ConvertFrom-Json
    if ($result.return_code -ne 0) { throw ($part.name+': '+$result.error_string) }
    $plate=$result.sliced_plates[0]
    $target=Join-Path $individualRoot ($part.name+'.gcode.3mf')
    Copy-Item -LiteralPath (Join-Path $partWork 'sliced.3mf') -Destination $target
    $results += [PSCustomObject]@{name=$part.name;file=('INDIVIDUAL/'+$part.name+'.gcode.3mf');seconds=$plate.total_predication;filament_changes=$plate.filament_change_times;filaments=$plate.filaments}
    Write-Output ($part.name+': '+[math]::Round($plate.total_predication/60,1)+' min')
    $results | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $jobRoot $reportName) -Encoding utf8
    Start-Sleep -Milliseconds 300
}
Write-Output ('Finished '+$results.Count+' individual slices.')
