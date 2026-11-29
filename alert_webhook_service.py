#!/usr/bin/env python3
"""
Improved Telegram Alert Webhook Service
Receives alerts from Prometheus AlertManager and forwards to Telegram
"""

import os
import json
import requests
from datetime import datetime
from flask import Flask, request, jsonify
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Конфигурация Telegram
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID', '')

def validate_config():
    """Проверить конфигурацию Telegram"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.warning("⚠️ Telegram credentials not fully configured!")
        logger.warning(f"   BOT_TOKEN: {'✓' if TELEGRAM_BOT_TOKEN else '✗ NOT SET'}")
        logger.warning(f"   CHAT_ID: {'✓' if TELEGRAM_CHAT_ID else '✗ NOT SET'}")
        return False
    return True

def send_telegram_message(message_text):
    """Отправить сообщение в Telegram"""
    if not validate_config():
        logger.error("Cannot send message - Telegram not configured")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    payload = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message_text,
        'parse_mode': 'HTML'
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            logger.info("✅ Message sent to Telegram successfully")
            return True
        else:
            error_data = response.json() if response.headers.get('content-type') == 'application/json' else response.text
            logger.error(f"❌ Failed to send Telegram message: {response.status_code} - {error_data}")
            return False
            
    except requests.exceptions.Timeout:
        logger.error("❌ Timeout sending message to Telegram API")
        return False
    except requests.exceptions.ConnectionError:
        logger.error("❌ Connection error to Telegram API")
        return False
    except Exception as e:
        logger.error(f"❌ Error sending message: {type(e).__name__}: {e}")
        return False

def format_alert_message(alert):
    """Форматировать одно уведомление в красивое сообщение"""
    status = alert.get('status', 'unknown')
    labels = alert.get('labels', {})
    annotations = alert.get('annotations', {})
    
    severity = labels.get('severity', 'unknown').upper()
    alert_name = labels.get('alertname', 'Unknown Alert')
    summary = annotations.get('summary', 'No summary')
    description = annotations.get('description', 'No description')
    
    # Эмодзи для статуса
    status_emoji = "🔴 FIRING" if status == "firing" else "🟢 RESOLVED"
    
    # Эмодзи для severity
    severity_emoji = {
        'CRITICAL': '🚨',
        'WARNING': '⚠️',
        'INFO': 'ℹ️'
    }.get(severity, '📢')
    
    timestamp = datetime.now().strftime('%H:%M:%S')
    
    message = (
        f"<b>{severity_emoji} {status_emoji}</b>\n\n"
        f"<b>Alert:</b> <code>{alert_name}</code>\n"
        f"<b>Severity:</b> <code>{severity}</code>\n"
        f"<b>Summary:</b> {summary}\n"
        f"<b>Details:</b> <code>{description}</code>\n"
        f"\n<i>Time: {timestamp}</i>"
    )
    
    return message

@app.route('/alert', methods=['POST'])
def receive_alert():
    """Обработать POST запрос с алертом от AlertManager"""
    
    try:
        data = request.get_json()
        
        if not data:
            logger.warning("Empty alert data received")
            return jsonify({'status': 'error', 'message': 'Empty data'}), 400
        
        alerts = data.get('alerts', [])
        
        if not alerts:
            logger.info("No alerts in payload")
            return jsonify({'status': 'ok', 'alerts_count': 0}), 200
        
        logger.info(f"📨 Received {len(alerts)} alert(s)")
        
        # Обработать каждое уведомление
        for idx, alert in enumerate(alerts, 1):
            try:
                message = format_alert_message(alert)
                logger.info(f"Alert {idx}/{len(alerts)}: {alert.get('labels', {}).get('alertname', 'Unknown')}")
                
                # Отправить в Telegram
                send_telegram_message(message)
                
            except Exception as e:
                logger.error(f"Error processing alert {idx}: {e}")
                continue
        
        return jsonify({'status': 'ok', 'alerts_count': len(alerts)}), 200
        
    except json.JSONDecodeError:
        logger.error("Invalid JSON in request")
        return jsonify({'status': 'error', 'message': 'Invalid JSON'}), 400
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Проверка здоровья сервиса"""
    config_ok = validate_config()
    
    status = 'healthy' if config_ok else 'degraded'
    
    return jsonify({
        'status': status,
        'service': 'telegram-alert-webhook',
        'telegram_configured': config_ok,
        'timestamp': datetime.now().isoformat()
    }), 200 if config_ok else 206

@app.route('/', methods=['GET'])
def root():
    """Главная страница"""
    return jsonify({
        'service': 'Prometheus AlertManager Telegram Webhook',
        'version': '1.0',
        'endpoints': {
            'POST /alert': 'Receive alerts from AlertManager',
            'GET /health': 'Health check'
        }
    }), 200

if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("🚀 Starting Telegram Alert Webhook Service")
    logger.info("=" * 60)
    
    if validate_config():
        logger.info("✅ Telegram configuration OK")
    else:
        logger.warning("⚠️  Telegram configuration incomplete")
    
    logger.info("📡 Listening on http://0.0.0.0:5555")
    logger.info("📨 POST /alert - for AlertManager webhook")
    logger.info("=" * 60)
    
    app.run(host='0.0.0.0', port=5555, debug=False)
