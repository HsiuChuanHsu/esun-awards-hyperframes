param([Parameter(Mandatory = $true)][string]$Executable)
$ErrorActionPreference = 'Stop'

$testRoot = Join-Path $PSScriptRoot '..\out\Windows QA 中文 路徑'
New-Item -ItemType Directory -Force -Path $testRoot | Out-Null
$exe = Join-Path $testRoot 'EsunAwardsHyperFrames.exe'
Copy-Item -Force $Executable $exe
$runtimeRoot = Join-Path $testRoot 'Local App Data'
New-Item -ItemType Directory -Force -Path $runtimeRoot | Out-Null
$stdout = Join-Path $testRoot 'stdout.log'
$stderr = Join-Path $testRoot 'stderr.log'

# Keep the standard port occupied to confirm the app selects an available port.
$blocker = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 8080)
$blocker.Start()
$oldLocalAppData = $env:LOCALAPPDATA
$oldNoOpen = $env:ESUN_NO_OPEN
$oldPath = $env:PATH
$process = $null
try {
  $env:LOCALAPPDATA = $runtimeRoot
  $env:ESUN_NO_OPEN = '1'
  # The launched app can find Windows system tools but not Node or npm.
  $env:PATH = Join-Path $env:SystemRoot 'System32'
  $process = Start-Process -FilePath $exe -PassThru -WindowStyle Hidden -RedirectStandardOutput $stdout -RedirectStandardError $stderr
  $url = $null
  $deadline = (Get-Date).AddSeconds(45)
  while ((Get-Date) -lt $deadline -and -not $url) {
    if ($process.HasExited) { throw "Executable exited with code $($process.ExitCode): $(Get-Content $stderr -Raw)" }
    if (Test-Path $stdout) {
      $text = Get-Content $stdout -Raw
      if ($text -match 'http://127\.0\.0\.1:(\d+)/live\.html') { $url = $Matches[0] }
    }
    Start-Sleep -Milliseconds 300
  }
  if (-not $url) { throw "Executable did not announce a server URL. stdout=$(Get-Content $stdout -Raw -ErrorAction SilentlyContinue) stderr=$(Get-Content $stderr -Raw -ErrorAction SilentlyContinue)" }

  $base = $url -replace '/live\.html$', ''
  $live = Invoke-WebRequest "$base/live.html" -UseBasicParsing
  if ($live.StatusCode -ne 200 -or $live.Content -notmatch 'corporate-orchestral-loop-30s\.wav') { throw 'live.html was not served correctly.' }
  $settings = Invoke-WebRequest "$base/settings.html" -UseBasicParsing
  if ($settings.StatusCode -ne 200 -or $settings.Content -notmatch '資料設定') { throw 'settings.html was not served correctly.' }
  $audio = Invoke-WebRequest "$base/assets/audio/corporate-orchestral-loop-30s.wav" -Headers @{ Range = 'bytes=0-31' } -UseBasicParsing
  if ($audio.StatusCode -ne 206 -or $audio.RawContentLength -ne 32) { throw 'Audio byte-range response was not correct.' }
  Write-Output "SEA smoke check passed: $url"
}
finally {
  if ($process -and -not $process.HasExited) { Stop-Process -Id $process.Id -Force }
  $blocker.Stop()
  $env:LOCALAPPDATA = $oldLocalAppData
  $env:ESUN_NO_OPEN = $oldNoOpen
  $env:PATH = $oldPath
}
