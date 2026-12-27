# Створює на робочому столі ярлики Okavo Pilot, Okavo Scope і Okavo Bridge.
# Pilot і Scope відкриваються окремим вікном (Edge або Chrome у режимі програми), Bridge запускає start.bat.
# Нічого не завантажує й не змінює в системі, крім ярликів і значків у %LOCALAPPDATA%\Okavo.
$ErrorActionPreference = 'Stop'

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$bridgeDir = Split-Path -Parent $here
$startBat = Join-Path $bridgeDir 'start.bat'
$iconDir = Join-Path $env:LOCALAPPDATA 'Okavo'
$desktop = [Environment]::GetFolderPath('Desktop')

function Find-Browser {
  foreach ($exe in 'msedge.exe', 'chrome.exe') {
    foreach ($hive in 'HKCU:', 'HKLM:') {
      $key = "$hive\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\$exe"
      if (Test-Path $key) {
        $path = (Get-ItemProperty $key).'(default)'
        if ($path -and (Test-Path $path)) { return $path }
      }
    }
  }
  return $null
}

function New-OkavoShortcut([string]$Name, [string]$Target, [string]$Arguments, [string]$WorkDir, [string]$Icon, [string]$Description) {
  $shell = New-Object -ComObject WScript.Shell
  $lnk = $shell.CreateShortcut((Join-Path $desktop "$Name.lnk"))
  $lnk.TargetPath = $Target
  $lnk.Arguments = $Arguments
  if ($WorkDir) { $lnk.WorkingDirectory = $WorkDir }
  $lnk.IconLocation = "$Icon,0"
  $lnk.Description = $Description
  $lnk.Save()
  Write-Host "  [OK] $Name"
}

if (-not (Test-Path $startBat)) { throw "Не знайдено start.bat у $bridgeDir. Запустіть цей файл з теки windows всередині Okavo Bridge." }
New-Item -ItemType Directory -Force -Path $iconDir | Out-Null
foreach ($ico in 'okavo-pilot.ico', 'okavo-scope.ico', 'okavo-bridge.ico') { Copy-Item -Force (Join-Path $here $ico) (Join-Path $iconDir $ico) }

$browser = Find-Browser
$web = @(
  @{ Name = 'Okavo Pilot'; Url = 'https://koloss10.github.io/Orbix/'; Icon = 'okavo-pilot.ico'; Desc = 'Okavo Pilot — торгові боти (Demo/Testnet)' },
  @{ Name = 'Okavo Scope'; Url = 'https://koloss10.github.io/cryptoscreener/'; Icon = 'okavo-scope.ico'; Desc = 'Okavo Scope — скринер криптовалют' }
)
Write-Host 'Створюю ярлики на робочому столі:'
foreach ($app in $web) {
  $icon = Join-Path $iconDir $app.Icon
  if ($browser) { New-OkavoShortcut $app.Name $browser "--app=$($app.Url)" '' $icon $app.Desc }
  else { New-OkavoShortcut $app.Name 'explorer.exe' $app.Url '' $icon $app.Desc }
}
New-OkavoShortcut 'Okavo Bridge' $startBat '' $bridgeDir (Join-Path $iconDir 'okavo-bridge.ico') 'Okavo Bridge — арбітражний скрінер (запускає start.bat)'

if (-not $browser) { Write-Host 'Edge або Chrome не знайдено: Pilot і Scope відкриватимуться у звичайному браузері.' }
Write-Host 'Готово. Якщо перенесете теку Okavo Bridge, запустіть цей файл ще раз.'
