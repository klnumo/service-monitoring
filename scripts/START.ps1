# ============================================
# Лабораторная работа №10 - Запуск системы
# ============================================
# PowerShell скрипт для полного запуска мониторинга

$ErrorActionPreference = "Stop"

function Write-Header {
    param([string]$text)
    Write-Host ""
    Write-Host "======================================"  -ForegroundColor Cyan
    Write-Host $text -ForegroundColor Cyan
    Write-Host "======================================"  -ForegroundColor Cyan
}

function Write-Step {
    param([string]$text, [int]$step, [int]$total)
    Write-Host ""
    Write-Host "[$step/$total] $text" -ForegroundColor Yellow
}

function Test-Docker {
    try {
        docker --version | Out-Null
        docker ps | Out-Null
        return $true
    }
    catch {
        return $false
    }
}

# Начало
Write-Header "Система мониторинга облачных ресурсов"

# Проверка Docker
Write-Step "Проверка Docker" 1 4
if (-not (Test-Docker)) {
    Write-Host "ERROR: Docker не установлен или не запущен!" -ForegroundColor Red
    exit 1
}
Write-Host "Docker: OK" -ForegroundColor Green

# Запуск контейнеров
Write-Step "Запуск Docker контейнеров" 2 4
Set-Location (Split-Path $PSScriptRoot -Parent)
docker-compose up -d 2>&1 | Out-Null
Write-Host "Docker контейнеры: OK" -ForegroundColor Green

# Ожидание инициализации
Write-Step "Ожидание инициализации сервисов (20 сек)" 3 4
for ($i = 20; $i -gt 0; $i--) {
    Write-Host "`rОжидание: $i сек" -NoNewline
    Start-Sleep -Seconds 1
}
Write-Host ""

# Проверка статуса
Write-Step "Проверка статуса контейнеров" 4 4
docker-compose ps

# Вывод информации
Write-Header "Система запущена успешно!"

Write-Host ""
Write-Host "Доступные сервисы:" -ForegroundColor Green
Write-Host "  - Flask App:     http://localhost:5000"
Write-Host "  - Prometheus:    http://localhost:9090"
Write-Host "  - Grafana:       http://localhost:3000 (login from .env)"
Write-Host "  - Uptime Kuma:   http://localhost:3001"

Write-Host ""
Write-Host "Дополнительные команды:" -ForegroundColor Green
Write-Host "  - Просмотр логов:  docker-compose logs -f webapp"
Write-Host "  - Остановка:       docker-compose down"
Write-Host "  - Нагрузка:        python load_generator.py"
Write-Host "  - Telegram алерты: python alert_webhook.py"

Write-Host ""
Write-Host "Откройте браузер и перейдите на http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
