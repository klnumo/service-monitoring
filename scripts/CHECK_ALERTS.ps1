#!/usr/bin/env powershell

# 🔍 Скрипт для проверки статуса Telegram алертов

Set-Location (Split-Path $PSScriptRoot -Parent)
Write-Host "`n" -ForegroundColor Cyan
Write-Host "═════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  📊 ПРОВЕРКА СТАТУСА TELEGRAM И АЛЕРТОВ" -ForegroundColor Green
Write-Host "═════════════════════════════════════════════════════`n" -ForegroundColor Cyan

# 1. Проверка контейнеров
Write-Host "1️⃣  Статус контейнеров:" -ForegroundColor Yellow
docker-compose ps --format "table {{.Name}}\t{{.Status}}"

Write-Host "`n2️⃣  Проверка webhook сервиса:" -ForegroundColor Yellow
try {
    $webhook_health = Invoke-RestMethod -Uri http://localhost:5555/health -UseBasicParsing
    Write-Host "✅ Webhook: ЗДОРОВ" -ForegroundColor Green
    Write-Host "   - Service: $($webhook_health.service)" -ForegroundColor Green
    Write-Host "   - Telegram configured: $($webhook_health.telegram_configured)" -ForegroundColor Green
} catch {
    Write-Host "❌ Webhook недоступен" -ForegroundColor Red
}

Write-Host "`n3️⃣  Логи AlertManager Webhook:" -ForegroundColor Yellow
docker-compose logs alertmanager-webhook --tail=3

Write-Host "`n4️⃣  Проверка алертов в Prometheus:" -ForegroundColor Yellow
try {
    $alerts_response = Invoke-RestMethod -Uri http://localhost:9090/api/v1/alerts -UseBasicParsing
    $alert_data = $alerts_response.data
    
    if ($alert_data -and $alert_data.Count -gt 0) {
        Write-Host "   Найдено $($alert_data.Count) алерт(ов):" -ForegroundColor Green
        foreach ($alert in $alert_data) {
            $alert_name = $alert.labels.alertname
            $alert_state = $alert.state
            $severity = $alert.labels.severity
            Write-Host "   - [$alert_state] $alert_name (severity: $severity)" -ForegroundColor Cyan
        }
    } else {
        Write-Host "   ℹ️  Активных алертов не найдено" -ForegroundColor Cyan
    }
} catch {
    Write-Host "   ⚠️  Не удалось получить алерты из Prometheus" -ForegroundColor Yellow
}

Write-Host "`n5️⃣  Точки доступа:" -ForegroundColor Yellow
Write-Host "   📍 Prometheus Alerts: http://localhost:9090/alerts" -ForegroundColor Cyan
Write-Host "   📍 AlertManager: http://localhost:9093" -ForegroundColor Cyan
Write-Host "   📍 Webhook Health: http://localhost:5555/health" -ForegroundColor Cyan

Write-Host "`n════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "✅ Проверка завершена" -ForegroundColor Green
Write-Host "════════════════════════════════════════════════════`n" -ForegroundColor Cyan
