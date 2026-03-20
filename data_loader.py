import requests
import time
import os
import sys
from dotenv import load_dotenv
import clickhouse_connect
import subprocess

load_dotenv()

def get_client():
    try:
        return clickhouse_connect.get_client(
            host=os.getenv('HOST'),
            port=int(os.getenv('PORT')),
            username=os.getenv('USER'),
            password=os.getenv('PASSWORD'),
            database=os.getenv('DB')
        )
    except Exception as e:
        raise Exception(f"Не удалось подключиться к ClickHouse. Ошибка: {e}")
    
def get_data():
    url = os.getenv('URL')
    try_limit = 5
    delay = 2
    with requests.Session() as session:
        for attempt in range(1, try_limit + 1):
            try:
                response = session.get(url, timeout=10)
                response.raise_for_status()
                return response.text
                # Обработка ошибок 429 и 5xx
            except requests.exceptions.HTTPError as e:
                if response.status_code == 429 or 500 <= response.status_code < 600:
                    print(f"Попытка {attempt}: Получен статус {response.status_code}. Повтор через {delay} секунд.")
                else:
                    raise Exception(f"HTTP ошибка: {e}")
                
            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
                raise Exception(f"Попытка {attempt}: Сетвевая ошибка {e}")
                
            if attempt < try_limit:
                time.sleep(delay)
                delay *= 2  # Увеличиваем таймаут для следующей попытки на 2 секунды, 2 -> 4 -> 8 -> 16.
            else:
                # Выбрасываем ошибку после 5 неудачных попыток 
                raise Exception(f"Не удалось получить данные после {try_limit} попыток. Ошибка: {response.status_code}")

def upload_date(json_data):
    client = None
    try:
        client = get_client()
        client.insert('RAW_TABLE', [[json_data]], column_names=['raw_data'])
        client.command('OPTIMIZE TABLE PARSED_TABLE FINAL')
    except Exception as e:
        raise Exception(f"Ошибка при обработке данных: {e}")
    finally:
        if client:
            client.close()
        
def dtv_run():
    try:
        result = subprocess.run(
            ['dbt', 'run', '--profiles-dir', '.'],
            cwd="./Task_test_project", 
            env=os.environ,  
        )
        if result.returncode != 0:
            raise Exception(f"код {result.returncode}")
    except Exception as e:
        raise Exception(f"Ошибка при выполнении {e}")

if __name__ == "__main__":
    try:
        raw_json = get_data()
        upload_date(raw_json)
        dtv_run()
    except Exception as e:
        print(f"Ошибка: {e}")
        sys.exit(1)