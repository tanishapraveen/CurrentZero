param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet("start", "stop", "clean", "status", "validate")]
    [string]$Action
)

$ErrorActionPreference = "Stop"
$RepositoryRoot = Split-Path -Parent $PSScriptRoot
$EnvironmentFile = Join-Path $RepositoryRoot ".env.compose"
$ComposeFile = Join-Path $RepositoryRoot "compose.yaml"
$PublicDockerConfig = Join-Path $env:LOCALAPPDATA "QuishGuard\docker-public"
$PublicDockerConfigFile = Join-Path $PublicDockerConfig "config.json"
$DockerPluginDirectory = Join-Path $env:USERPROFILE ".docker\cli-plugins"
$DockerCommand = Get-Command "docker" -ErrorAction SilentlyContinue
if ($null -ne $DockerCommand) {
    $DockerExecutable = $DockerCommand.Source
} else {
    $DockerExecutable = Join-Path $env:LOCALAPPDATA (
        "Programs\DockerDesktop\resources\bin\docker.exe"
    )
}

if (-not (Test-Path -LiteralPath $EnvironmentFile)) {
    throw "Missing .env.compose. Run: python scripts/bootstrap_local_env.py"
}
if (-not (Test-Path -LiteralPath $DockerExecutable)) {
    throw "Docker CLI was not found. Start Docker Desktop and try again."
}
if (-not (Test-Path -LiteralPath $PublicDockerConfig)) {
    New-Item -ItemType Directory -Path $PublicDockerConfig | Out-Null
}
$PublicConfig = @{
    auths = @{}
    cliPluginsExtraDirs = @($DockerPluginDirectory)
} | ConvertTo-Json
Set-Content -LiteralPath $PublicDockerConfigFile -Value $PublicConfig

$ComposeArguments = @(
    "--config", $PublicDockerConfig,
    "compose",
    "--env-file", $EnvironmentFile,
    "--file", $ComposeFile
)

switch ($Action) {
    "start" {
        & $DockerExecutable @ComposeArguments up --detach --wait
    }
    "stop" {
        & $DockerExecutable @ComposeArguments down --remove-orphans
    }
    "clean" {
        & $DockerExecutable @ComposeArguments down --volumes --remove-orphans
    }
    "status" {
        & $DockerExecutable @ComposeArguments ps
    }
    "validate" {
        & $DockerExecutable @ComposeArguments config --quiet
    }
}

if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}
