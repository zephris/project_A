param([string]$StartAt='',[string]$Only='')
$ErrorActionPreference='Stop'
$jobRoot=Join-Path $PSScriptRoot 'FLAT_BEDS'
$layout=Get-Content -LiteralPath (Join-Path $jobRoot 'layout.json') -Raw | ConvertFrom-Json
$results=@()
if ($StartAt -or $Only) {$results=@(Get-Content -LiteralPath (Join-Path $jobRoot 'slice-results.json') -Raw -Encoding utf8 | ConvertFrom-Json)}
$active= -not [bool]$StartAt
foreach ($job in $layout.jobs) {
    if ($Only -and $job.name -ne $Only) {continue}
    $results=@($results | Where-Object {$_.name -ne $job.name})
    if ($job.name -eq $StartAt) {$active=$true}
    if (-not $active) {continue}
    $partWork=Join-Path $jobRoot ('work/'+$job.name)
    $filaments=Join-Path $jobRoot 'presets/PLA.json'
    if ($job.support) {$filaments+=';'+(Join-Path $jobRoot 'presets/PETG_interface.json')}
    $args=@('--load-settings',('"'+(Join-Path $jobRoot 'presets/printer.json')+';'+(Join-Path $jobRoot ('presets/'+$job.profile))+'"'),
      '--load-filaments',('"'+$filaments+'"'),
      '--curr-bed-type','"Textured PEI Plate"','--arrange','0','--slice','0','--debug','1',
      '--outputdir',('"'+$partWork+'"'),'--export-3mf','sliced.3mf',('"'+(Join-Path $partWork 'source.3mf')+'"'))
    $resultFile=Join-Path $partWork 'result.json';$success=$false
    foreach ($attempt in 1..3) {
        $started=[DateTime]::UtcNow
        $process=Start-Process -FilePath 'D:/Bambu Studio/bambu-studio.exe' -ArgumentList $args -WorkingDirectory $partWork -WindowStyle Hidden -Wait -PassThru -RedirectStandardOutput (Join-Path $partWork 'stdout.log') -RedirectStandardError (Join-Path $partWork 'stderr.log')
        if ($process.ExitCode -eq 0 -and (Test-Path -LiteralPath $resultFile) -and (Get-Item -LiteralPath $resultFile).LastWriteTimeUtc -ge $started.AddSeconds(-2)) {$success=$true;break}
        Start-Sleep -Seconds 1
    }
    if (-not $success) {throw ('Slice failed: '+$job.name+' exit '+$process.ExitCode+'; see '+$partWork)}
    $result=Get-Content -LiteralPath $resultFile -Raw | ConvertFrom-Json
    if ($result.return_code -ne 0) {throw ($job.name+': '+$result.error_string)}
    Copy-Item -LiteralPath (Join-Path $partWork 'sliced.3mf') -Destination (Join-Path $jobRoot ($job.name+'.gcode.3mf'))
    $results+= [PSCustomObject]@{name=$job.name;result=$result}
    $results | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $jobRoot 'slice-results.json') -Encoding utf8
    Write-Output ($job.name+': '+[math]::Round($result.sliced_plates[0].total_predication/60,1)+' min')
    Start-Sleep -Milliseconds 300
}
