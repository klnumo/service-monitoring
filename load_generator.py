#!/usr/bin/env python3
"""
Скрипт для нагрузочного тестирования приложения
для генерации метрик для мониторинга
"""

import requests
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor
import sys

class LoadGenerator:
    def __init__(self, base_url="http://localhost:5000", num_threads=5):
        self.base_url = base_url
        self.num_threads = num_threads
        self.endpoints = [
            '/',
            '/health',
            '/metrics',
            '/error',
        ]
        self.running = True
    
    def make_request(self):
        """Выполнить случайный HTTP запрос"""
        endpoint = random.choice(self.endpoints)
        url = f"{self.base_url}{endpoint}"
        
        try:
            if endpoint == '/error':
                # Некоторые запросы должны быть ошибками
                response = requests.get(url, timeout=5)
            else:
                response = requests.get(url, timeout=5)
            
            status_code = response.status_code
            return True, status_code
        except requests.exceptions.RequestException as e:
            return False, str(e)
    
    def worker(self, worker_id, requests_per_second=1):
        """Рабочий поток для генерирования нагрузки"""
        print(f"Worker {worker_id} started (rate: {requests_per_second} req/sec)")
        
        while self.running:
            try:
                success, result = self.make_request()
                
                if success:
                    print(f"[Worker {worker_id}] Request successful (status: {result})")
                else:
                    print(f"[Worker {worker_id}] Request failed ({result})")
                
                time.sleep(1.0 / requests_per_second)
            except Exception as e:
                print(f"[Worker {worker_id}] Error: {e}")
                time.sleep(1)
    
    def start(self, duration=None, requests_per_second=1):
        """Запустить нагрузочное тестирование"""
        print(f"\nStarting load generation with {self.num_threads} threads")
        print(f"Base URL: {self.base_url}")
        print(f"Rate: {requests_per_second} req/sec per thread")
        
        with ThreadPoolExecutor(max_workers=self.num_threads) as executor:
            futures = []
            for i in range(self.num_threads):
                future = executor.submit(self.worker, i, requests_per_second)
                futures.append(future)
            
            start_time = time.time()
            
            try:
                if duration:
                    while time.time() - start_time < duration:
                        time.sleep(1)
                    self.stop()
                else:
                    # Бесконечно пока не нажмут Ctrl+C
                    for future in futures:
                        future.result()
            except KeyboardInterrupt:
                print("\nStopping load generation...")
                self.stop()
    
    def stop(self):
        """Остановить нагрузочное тестирование"""
        self.running = False
        print("Load generation stopped")

def main():
    """Главная функция"""
    base_url = "http://localhost:5000"
    num_threads = 3
    requests_per_second = 2
    duration = None  # None = бесконечно
    
    # Парсинг аргументов
    if len(sys.argv) > 1:
        num_threads = int(sys.argv[1])
    if len(sys.argv) > 2:
        requests_per_second = int(sys.argv[2])
    if len(sys.argv) > 3:
        duration = int(sys.argv[3])
    
    print("=" * 50)
    print("Prometheus Load Generator")
    print("=" * 50)
    print(f"Threads: {num_threads}")
    print(f"Rate: {requests_per_second} req/sec per thread")
    print(f"Duration: {duration}s" if duration else "Duration: infinite (Ctrl+C to stop)")
    print("=" * 50)
    
    generator = LoadGenerator(base_url, num_threads)
    generator.start(duration, requests_per_second)

if __name__ == '__main__':
    main()
