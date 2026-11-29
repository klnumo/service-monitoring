from flask import Flask
from prometheus_client import Counter, Gauge, Histogram, generate_latest
import psutil
import time
from datetime import datetime
import threading

app = Flask(__name__)

# Метрики
request_count = Counter('app_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
request_duration = Histogram('app_request_duration_seconds', 'HTTP request duration', ['endpoint'])
active_connections = Gauge('app_active_connections', 'Active connections')

# Системные метрики
cpu_usage = Gauge('system_cpu_percent', 'CPU usage percentage')
memory_usage = Gauge('system_memory_percent', 'Memory usage percentage')
disk_usage = Gauge('system_disk_percent', 'Disk usage percentage')
app_uptime = Gauge('app_uptime_seconds', 'Application uptime in seconds')

app_start_time = time.time()
request_start_time = {}

def update_system_metrics():
    """Обновлять системные метрики каждые 5 секунд"""
    while True:
        try:
            cpu_usage.set(psutil.cpu_percent(interval=1))
            memory_usage.set(psutil.virtual_memory().percent)
            disk_usage.set(psutil.disk_usage('/').percent)
            app_uptime.set(time.time() - app_start_time)
        except Exception as e:
            print(f"Error updating metrics: {e}")
        time.sleep(5)

# Запуск потока для обновления метрик
metrics_thread = threading.Thread(target=update_system_metrics, daemon=True)
metrics_thread.start()

@app.before_request
def before_request():
    """Записывать время начала запроса"""
    from flask import request
    request_start_time[id(request)] = time.time()
    active_connections.inc()

@app.after_request
def after_request(response):
    """Записывать метрики после обработки запроса"""
    from flask import request
    request_id = id(request)
    
    if request_id in request_start_time:
        duration = time.time() - request_start_time[request_id]
        request_duration.labels(endpoint=request.path).observe(duration)
        del request_start_time[request_id]
    
    request_count.labels(method=request.method, endpoint=request.path, status=response.status_code).inc()
    active_connections.dec()
    
    return response

@app.route('/')
def index():
    """Главная страница"""
    return {
        'status': 'OK',
        'message': 'Cloud Monitoring Lab Application',
        'timestamp': datetime.now().isoformat(),
        'uptime': time.time() - app_start_time
    }

@app.route('/health')
def health():
    """Проверка здоровья приложения"""
    return {
        'status': 'healthy',
        'cpu': psutil.cpu_percent(),
        'memory': psutil.virtual_memory().percent,
        'disk': psutil.disk_usage('/').percent
    }

@app.route('/metrics')
def metrics():
    """Prometheus метрики"""
    return generate_latest(), 200, {'Content-Type': 'text/plain; charset=utf-8'}

@app.route('/error')
def error():
    """Эндпоинт для тестирования ошибок"""
    raise Exception("Test error for monitoring")

@app.errorhandler(Exception)
def handle_error(error):
    """Обработка ошибок"""
    return {
        'status': 'error',
        'message': str(error),
        'timestamp': datetime.now().isoformat()
    }, 500

if __name__ == '__main__':
    print("Starting Flask app on http://localhost:5000")
    print("Metrics available at http://localhost:5000/metrics")
    app.run(host='0.0.0.0', port=5000, debug=False)
