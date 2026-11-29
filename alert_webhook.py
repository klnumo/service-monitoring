#!/usr/bin/env python3
"""
Скрипт для получения алертов из Prometheus и отправки в Telegram
"""

import os
import json
import requests
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

class AlertHandler(BaseHTTPRequestHandler):
    """Обработчик HTTP запросов для алертов"""
    
    def do_POST(self):
        """Обработка POST запроса с алертом"""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)
        
        try:
            alert_data = json.loads(body.decode('utf-8'))
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'ok'}).encode('utf-8'))
            
            # Обработка алертов
            handle_alerts(alert_data)
        except Exception as e:
            print(f"Error processing alert: {e}")
            self.send_response(500)
            self.end_headers()
    
    def log_message(self, format, *args):
        """Отключить логирование по умолчанию"""
        pass

def handle_alerts(alert_data):
    """Отправить алерты в Telegram"""
    telegram_token = os.environ.get('TELEGRAM_BOT_TOKEN')
    telegram_chat_id = os.environ.get('TELEGRAM_CHAT_ID')
    
    if not telegram_token or not telegram_chat_id:
        print("Telegram credentials not configured")
        return
    
    alerts = alert_data.get('alerts', [])
    
    for alert in alerts:
        try:
            status = alert.get('status', 'unknown')
            labels = alert.get('labels', {})
            annotations = alert.get('annotations', {})
            
            message = format_alert_message(status, labels, annotations)
            send_telegram_message(telegram_token, telegram_chat_id, message)
        except Exception as e:
            print(f"Error sending telegram message: {e}")

def format_alert_message(status, labels, annotations):
    """Форматировать сообщение алерта"""
    severity = labels.get('severity', 'unknown').upper()
    alert_name = labels.get('alertname', 'Unknown Alert')
    summary = annotations.get('summary', 'No summary')
    description = annotations.get('description', 'No description')
    
    emoji = {
        'CRITICAL': '🚨',
        'WARNING': '⚠️',
        'INFO': 'ℹ️'
    }.get(severity, '📢')
    
    status_text = "TRIGGERED" if status == "firing" else "RESOLVED"
    status_emoji = "🔴" if status == "firing" else "🟢"
    
    message = (
        f"{emoji} <b>Alert {status_text}</b> {status_emoji}\n\n"
        f"<b>Severity:</b> {severity}\n"
        f"<b>Alert:</b> {alert_name}\n"
        f"<b>Summary:</b> {summary}\n"
        f"<b>Details:</b> {description}\n"
        f"<b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    
    return message

def send_telegram_message(token, chat_id, message):
    """Отправить сообщение в Telegram"""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    
    payload = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'HTML'
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            print(f"Message sent to Telegram successfully")
        else:
            print(f"Failed to send Telegram message: {response.status_code}")
    except Exception as e:
        print(f"Error sending message: {e}")

def run_server(port=9093):
    """Запустить HTTP сервер"""
    server_address = ('0.0.0.0', port)
    httpd = HTTPServer(server_address, AlertHandler)
    print(f"Alert webhook server listening on port {port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down webhook...")
        httpd.shutdown()

if __name__ == '__main__':
    print("Starting Prometheus Alert Webhook for Telegram")
    print("Telegram Token:", "set" if os.environ.get('TELEGRAM_BOT_TOKEN') else "NOT SET")
    print("Telegram Chat ID:", "set" if os.environ.get('TELEGRAM_CHAT_ID') else "NOT SET")
    run_server()
