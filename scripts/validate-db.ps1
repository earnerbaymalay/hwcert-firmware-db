#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Validates hwcert-firmware-db/firmware_database.json against fw-check's serde schema.
#>
param(
    [string]$DatabasePath = (Join-Path (Split-Path $PSScriptRoot -Parent) "firmware_database.json")
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $DatabasePath)) {
    Write-Error "Database file not found: $DatabasePath"
    exit 1
}

$raw = [System.IO.File]::ReadAllText($DatabasePath, [System.Text.UTF8Encoding]::new($false))
if ($raw.Length -gt 0 -and [int]$raw[0] -eq 0xFEFF) {
    Write-Error "firmware_database.json must be UTF-8 without BOM"
    exit 1
}

$db = $raw | ConvertFrom-Json
$validSeverities = @("Critical", "High", "Medium", "Low", "Info")

if ($null -eq $db.version -or $db.version -lt 1) {
    Write-Error "Invalid version field: $($db.version)"
    exit 1
}

[void][DateTimeOffset]::Parse($db.last_updated)

$props = @($db.entries.PSObject.Properties)
if ($props.Count -eq 0) {
    Write-Error "entries map must not be empty"
    exit 1
}

$checked = 0
$outdated = 0
$critical = 0

foreach ($prop in $props) {
    $key = $prop.Name
    $e = $prop.Value
    if ($e.device_id -ne $key) {
        Write-Error "Entry '$key' has mismatched device_id '$($e.device_id)'"
        exit 1
    }
    foreach ($req in @("vendor", "model", "current_version", "latest_version", "release_date", "severity", "description")) {
        if ([string]::IsNullOrWhiteSpace($e.$req)) {
            Write-Error "Entry '$key' missing required string field '$req'"
            exit 1
        }
    }
    [void][DateTimeOffset]::Parse($e.release_date)
    if ($validSeverities -notcontains $e.severity) {
        Write-Error "Entry '$key' has invalid UpdateSeverity '$($e.severity)'"
        exit 1
    }
    if ($null -ne $e.size_bytes -and [int64]$e.size_bytes -lt 0) {
        Write-Error "Entry '$key' has negative size_bytes"
        exit 1
    }
    $checked++
    if ($e.latest_version -ne $e.current_version) {
        $outdated++
        if ($e.severity -in @("Critical", "High")) {
            $critical++
        }
    }
}

Write-Host "[OK] firmware_database.json valid: version=$($db.version), checked=$checked, outdated=$outdated, critical_or_high=$critical" -ForegroundColor Green
