$ErrorActionPreference = "Stop"

function Fail([string]$message) {
    Write-Error $message
    exit 1
}

try {
    $root = Split-Path -Parent $PSScriptRoot
    Set-Location -LiteralPath $root

    $game = Join-Path $root "snake_game.py"
    if (-not (Test-Path -LiteralPath $game)) {
        Fail "snake_game.py was not found. Keep the project files together."
    }

    $runtimeDir = Join-Path $root "runtime"
    $pythonw = Join-Path $runtimeDir "pythonw.exe"
    $archive = Join-Path $root "runtime.zip"

    if (-not (Test-Path -LiteralPath $pythonw)) {
        if (Test-Path -LiteralPath $archive) {
            Write-Host "Preparing the bundled Python runtime (first run only)..."
            Add-Type -AssemblyName System.IO.Compression.FileSystem
            $stage = Join-Path $root ".runtime_stage"
            if (Test-Path -LiteralPath $stage) {
                Remove-Item -LiteralPath $stage -Recurse -Force
            }
            [System.IO.Compression.ZipFile]::ExtractToDirectory($archive, $stage)
            $unpacked = Join-Path $stage "runtime"
            if (-not (Test-Path -LiteralPath (Join-Path $unpacked "pythonw.exe"))) {
                Fail "runtime.zip is incomplete. Download it again from the repository."
            }
            if (Test-Path -LiteralPath $runtimeDir) {
                Remove-Item -LiteralPath $runtimeDir -Recurse -Force
            }
            Move-Item -LiteralPath $unpacked -Destination $runtimeDir
            Remove-Item -LiteralPath $stage -Recurse -Force
        }
        else {
            $installed = @(
                (Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\pythonw.exe"),
                (Join-Path $env:LOCALAPPDATA "Programs\Python\Python313\pythonw.exe"),
                (Join-Path $env:LOCALAPPDATA "Programs\Python\Python311\pythonw.exe")
            ) | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
            if (-not $installed) {
                Fail "Python runtime not found. Keep runtime.zip in the project folder."
            }
            $pythonw = $installed
        }
    }

    Start-Process -FilePath $pythonw `
        -ArgumentList @("-E", "-s", "-B", ('"' + $game + '"')) `
        -WorkingDirectory $root | Out-Null
}
catch {
    Write-Error ("Could not start Nokia Snake: " + $_.Exception.Message)
    exit 1
}
