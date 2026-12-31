# =====================================================================
# monitor_gate.ps1 - Moonshine session infrastructure monitor
# ---------------------------------------------------------------------
# Purpose (infrastructure only):
#   1. Detect agent death (no new provider rounds for ~60 min AND no python.exe).
#   2. Detect verification gate results (verify* artifacts appearing in workspace).
#
# IMPORTANT: This script ONLY reads file names and timestamps. It NEVER
# prints agent text content (only the LENGTH of response previews), never
# restarts the agent, and contains no math/mechanism content.
# All output is in English to avoid code-page issues.
# =====================================================================

param(
    [string]$SessionDir = 'D:\人工智能与数学\Moonshine\moonshine-home\sessions\session-f2a321895b',
    [string]$ProjWs     = 'D:\人工智能与数学\Moonshine\moonshine-home\projects\aztec_improved\workspace',
    [string]$LogFile    = 'D:\人工智能与数学\Moonshine\plans\monitor_log.txt',
    [string]$AlertFile  = 'D:\人工智能与数学\Moonshine\plans\monitor_alert.txt',
    [int]$IntervalSec   = 1800
)

$ErrorActionPreference = 'Continue'
$script:StartTime      = Get-Date
$script:LastRoundTime  = $null
$script:UnchangedCount = 0

function Write-Log {
    param([string]$Message)
    $line = '[' + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') + '] ' + $Message
    Write-Host $line
    Add-Content -Path $LogFile -Value $line -Encoding UTF8
}

function Write-Alert {
    param([string]$Message)
    Add-Content -Path $AlertFile -Value ('[' + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') + '] ' + $Message) -Encoding UTF8
    Write-Log ('ALERT WRITTEN: ' + $Message)
}

function Get-PythonCount {
    return @(Get-Process -Name python -ErrorAction SilentlyContinue).Count
}

function Invoke-Check {
    if (Test-Path -LiteralPath $AlertFile) {
        Write-Host '!!! ALERT PRESENT !!!'
    }

    # ---- round header ----
    $checkTime = 'CHECK_TIME=' + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
    Add-Content -Path $LogFile -Value $checkTime -Encoding UTF8
    Write-Host $checkTime

    # ---- a. last 3 entries of provider_rounds.jsonl (metadata only, no content) ----
    $roundsFile = Join-Path $SessionDir 'provider_rounds.jsonl'
    $lastCreatedAt = $null
    if (Test-Path -LiteralPath $roundsFile) {
        $lines = Get-Content -LiteralPath $roundsFile -Encoding UTF8 -Tail 3
        foreach ($ln in $lines) {
            try {
                $j = $ln | ConvertFrom-Json
                $previewLen = 0
                if ($null -ne $j.response_content_preview) {
                    $previewLen = ([string]$j.response_content_preview).Length
                }
                $tc = ''
                if ($null -ne $j.tool_call_names) {
                    $tc = (@($j.tool_call_names) | ForEach-Object { [string]$_ }) -join ','
                }
                Write-Log ('round: model_round={0} created_at={1} response_preview_len={2} tool_call_names=[{3}]' -f $j.model_round, $j.created_at, $previewLen, $tc)
                $lastCreatedAt = [string]$j.created_at
            }
            catch {
                Write-Log ('round parse error: ' + $_.Exception.Message)
            }
        }
    }
    else {
        Write-Log 'provider_rounds.jsonl not found'
    }

    # ---- b. death detection: unchanged last round for 2 consecutive checks AND no python.exe ----
    if ($lastCreatedAt) {
        if ($null -ne $script:LastRoundTime -and $lastCreatedAt -eq $script:LastRoundTime) {
            $script:UnchangedCount++
        }
        else {
            $script:UnchangedCount = 0
        }
        $script:LastRoundTime = $lastCreatedAt
    }
    $pyCount = Get-PythonCount
    if ($script:UnchangedCount -ge 2 -and $pyCount -eq 0) {
        Write-Alert 'DEAD: no new rounds for ~60min and no python.exe process'
    }

    # ---- c. verification gate detection ----
    $verifyFiles = @()
    if (Test-Path -LiteralPath $ProjWs) {
        $verifyFiles = @(Get-ChildItem -LiteralPath $ProjWs -Recurse -Filter 'verify*' -File -ErrorAction SilentlyContinue)
    }
    foreach ($vf in $verifyFiles) {
        Write-Log ('verify file: {0} LastWriteTime={1}' -f $vf.FullName, $vf.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss'))
    }
    $newVerify = @($verifyFiles | Where-Object { $_.LastWriteTime -gt $script:StartTime })
    if ($newVerify.Count -gt 0) {
        $names = (@($newVerify) | ForEach-Object { '{0} @ {1}' -f $_.FullName, $_.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss') }) -join '; '
        Write-Alert ('GATE: verify artifact(s) appeared - ' + $names)
    }

    $turnEvents = Join-Path $SessionDir 'turn_events.jsonl'
    if (Test-Path -LiteralPath $turnEvents) {
        $tail = Get-Content -LiteralPath $turnEvents -Encoding UTF8 -Tail 5
        foreach ($tl in $tail) {
            # timestamps/event names only - never emit text content
            try {
                $e = $tl | ConvertFrom-Json
                $type = ''
                $ts = ''
                if ($null -ne $e.type) { $type = [string]$e.type }
                if ($null -ne $e.timestamp) { $ts = [string]$e.timestamp }
                elseif ($null -ne $e.created_at) { $ts = [string]$e.created_at }
                Write-Log ('turn_event_tail: type={0} timestamp={1} line_len={2}' -f $type, $ts, ([string]$tl).Length)
            }
            catch {
                Write-Log ('turn_event_tail: non-json line, line_len={0}' -f ([string]$tl).Length)
            }
        }
    }
    else {
        Write-Log 'turn_events.jsonl not found'
    }

    # ---- d. latest 5 files in workspace\calculations ----
    $calcDir = Join-Path $ProjWs 'calculations'
    if (Test-Path -LiteralPath $calcDir) {
        $latest = Get-ChildItem -LiteralPath $calcDir -File -ErrorAction SilentlyContinue |
            Sort-Object LastWriteTime -Descending | Select-Object -First 5
        foreach ($f in $latest) {
            Write-Log ('calc: {0} LastWriteTime={1}' -f $f.Name, $f.LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss'))
        }
    }
    else {
        Write-Log 'calculations dir not found'
    }

    # ---- e. python.exe process count ----
    Write-Log ('python.exe process count: ' + $pyCount)
}

# ---- main loop with fatal-error capture ----
try {
    Write-Log ('monitor started; interval={0}s' -f $IntervalSec)
    while ($true) {
        try {
            Invoke-Check
        }
        catch {
            Write-Log ('check error (loop continues): ' + $_.Exception.Message)
        }
        Start-Sleep -Seconds $IntervalSec
    }
}
catch {
    Write-Alert ('SCRIPT_ERROR: ' + $_.Exception.Message)
    throw
}
