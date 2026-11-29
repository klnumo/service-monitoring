# ============================================
# Запуск нагрузочного тестирования
# ============================================

param(
    [int]$Threads = 5,
    [int]$RatePerSec = 2,
    [int]$DurationSec = 300
)

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Load Generator" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Параметры:" -ForegroundColor Yellow
Write-Host "  Потоков:       $Threads"
Write-Host "  Запросов/сек:  $RatePerSec"
Write-Host "  Длительность:  $DurationSec сек ($(if($DurationSec -eq 0) {'бесконечно'} else {$DurationSec/60 | ForEach-Object {[math]::Round($_, 1)} | ForEach-Object {"$_ мин"}}))"
Write-Host ""

Write-Host "Целевой сервис: http://localhost:5000" -ForegroundColor Green
Write-Host ""

Write-Host "Запуск нагрузочного тестирования..." -ForegroundColor Yellow
Write-Host ""

Set-Location (Split-Path $PSScriptRoot -Parent)

if ($DurationSec -eq 0) {
    python load_generator.py $Threads $RatePerSec
}
else {
    python load_generator.py $Threads $RatePerSec $DurationSec
}
