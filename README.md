# Service Monitoring

A monitoring and alerting stack for a small web service: a Flask app with Prometheus metrics, alert rules, Alertmanager with a webhook that forwards alerts to Telegram, Grafana, Uptime Kuma and a load generator, all started with Docker Compose.

![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ED)
![Prometheus](https://img.shields.io/badge/Prometheus-Alertmanager-E6522C)
![Grafana](https://img.shields.io/badge/Grafana-F46800)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%20Flask-3776AB)
[![CI](https://github.com/klnumo/service-monitoring/actions/workflows/ci.yml/badge.svg)](https://github.com/klnumo/service-monitoring/actions/workflows/ci.yml)

Lab work for the Cloud Computing course (5th semester, KazNU).

![Architecture](docs/images/monitoring-architecture.png)

## Tech stack

| Component | Role |
| --- | --- |
| Flask app (`app.py`) | Test web service that exposes `/metrics` with `prometheus_client` |
| Prometheus | Scrapes the app every 10 s, evaluates 6 alert rules |
| Alertmanager | Groups alerts and sends them to the webhook |
| Webhook service (`alert_webhook_service.py`) | Flask service that formats alerts and sends them to the Telegram Bot API |
| Grafana | Dashboards, Prometheus data source is provisioned automatically |
| Uptime Kuma | Availability checks |
| Load generator (`load_generator.py`) | Multi-threaded HTTP load, including the `/error` endpoint |

## Metrics

| Metric | Type | Description |
| --- | --- | --- |
| `app_requests_total{method,endpoint,status}` | Counter | HTTP requests |
| `app_request_duration_seconds{endpoint}` | Histogram | Request duration |
| `app_active_connections` | Gauge | Requests in progress |
| `app_uptime_seconds` | Gauge | Uptime |
| `system_cpu_percent`, `system_memory_percent`, `system_disk_percent` | Gauge | Host resources from `psutil`, updated every 5 s |

## Alert rules

| Alert | Condition | Severity |
| --- | --- | --- |
| HighCPUUsage | CPU > 80% for 2m | warning |
| HighMemoryUsage | Memory > 80% for 2m | warning |
| HighDiskUsage | Disk > 90% for 1m | critical |
| AppDown | `up{job="webapp"} == 0` for 1m | critical |
| HighErrorRate | rate of 5xx > 0.05/s for 5m | critical |
| SlowRequests | p95 latency > 2s for 5m | warning |

## Screenshots

![Prometheus targets and rules](docs/images/monitoring-screens.png)

## Project structure

```text
service-monitoring/
├── app.py                     # Flask app with metrics
├── alert_webhook_service.py   # Alertmanager → Telegram webhook (used in Compose)
├── alert_webhook.py           # standalone variant of the webhook (stdlib HTTP server)
├── load_generator.py
├── prometheus.yml             # scrape config + Alertmanager target
├── alert_rules.yml
├── alertmanager.yml
├── grafana/provisioning/      # Prometheus data source
├── Dockerfile, Dockerfile.webhook
├── docker-compose.yml
├── test_alert.json            # sample Alertmanager payload
└── scripts/                   # PowerShell helpers for Windows
```

## Running locally

```bash
cp .env.example .env    # set GRAFANA_ADMIN_PASSWORD, optionally TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID
docker compose up -d --build
```

| Service | URL |
| --- | --- |
| Flask app | http://localhost:5000 (`/`, `/health`, `/metrics`, `/error`) |
| Prometheus | http://localhost:9090 |
| Alertmanager | http://localhost:9093 |
| Telegram webhook | http://localhost:5555 (`POST /alert`, `GET /health`) |
| Grafana | http://localhost:3000 |
| Uptime Kuma | http://localhost:3001 |

Without a Telegram token the webhook still receives alerts and logs them, but does not send messages.

### Try the alerts

```bash
pip install -r requirements.txt
python load_generator.py 5 3 300                   # 5 threads, 3 req/s each, 300 s

docker compose pause webapp                         # AppDown fires after about 1 minute
docker compose unpause webapp

curl -X POST -H "Content-Type: application/json" \
     -d @test_alert.json http://localhost:5555/alert   # send a test alert straight to Telegram
```

On Windows the same steps are in `scripts/START.ps1`, `scripts/START_LOAD.ps1` and `scripts/CHECK_ALERTS.ps1`.

### Environment variables

| Variable | Purpose |
| --- | --- |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Telegram delivery of alerts |
| `GRAFANA_ADMIN_USER`, `GRAFANA_ADMIN_PASSWORD` | Grafana admin account |

## CI

[`ci.yml`](.github/workflows/ci.yml) lints the Python code with Ruff (syntax errors and undefined names), validates `docker-compose.yml`, checks the Prometheus config and rules with `promtool`, the Alertmanager config with `amtool`, and builds the two images.

There are no unit tests in this project.

## Кратко на русском

Лабораторная по облачным технологиям: мониторинг Flask-сервиса.
Prometheus собирает метрики приложения и системы, 6 правил алертов, Alertmanager отправляет алерты через webhook в Telegram.
Grafana и Uptime Kuma для визуализации и проверки доступности, генератор нагрузки для проверки алертов.
Запуск: `cp .env.example .env && docker compose up -d --build`. Токен бота и пароль Grafana задаются только через `.env`.
