"""
Пример кода, сгенерированный DeepSeek
Система сбора данных с микроконтроллера
Демонстрация качественного подхода к программированию
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional

class DataCollectionSystem:
    """
    Комплексная система сбора данных с микроконтроллеров
    Показывает структурированный подход DeepSeek к программированию
    """
    
    def __init__(self, database_path: str = 'sensor_data.db'):
        self.database_path = database_path
        self._initialize_database()
    
    def _initialize_database(self) -> None:
        """Инициализация базы данных с правильной структурой"""
        try:
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()
                
                # Создание основной таблицы для данных датчиков
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS sensor_readings (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        device_id TEXT NOT NULL,
                        temperature REAL CHECK(temperature BETWEEN -50 AND 100),
                        humidity REAL CHECK(humidity BETWEEN 0 AND 100),
                        pressure REAL,
                        analog_value INTEGER,
                        quality_score INTEGER DEFAULT 100,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Таблица для метаданных устройств
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS device_metadata (
                        device_id TEXT PRIMARY KEY,
                        device_type TEXT,
                        location TEXT,
                        firmware_version TEXT,
                        last_seen TIMESTAMP,
                        is_active BOOLEAN DEFAULT TRUE
                    )
                ''')
                
                conn.commit()
                print("✅ База данных инициализирована с оптимальной структурой")
                
        except sqlite3.Error as e:
            print(f"❌ Ошибка инициализации базы данных: {e}")
            raise
    
    def save_sensor_data(self, device_id: str, sensor_data: Dict) -> bool:
        """
        Сохранение данных датчиков с валидацией и обработкой ошибок
        """
        try:
            # Валидация входных данных
            if not self._validate_sensor_data(sensor_data):
                print("❌ Невалидные данные датчиков")
                return False
            
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()
                
                # Вставка данных с обработкой NULL значений
                cursor.execute('''
                    INSERT INTO sensor_readings 
                    (device_id, temperature, humidity, pressure, analog_value, quality_score)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    device_id,
                    sensor_data.get('temperature'),
                    sensor_data.get('humidity'),
                    sensor_data.get('pressure'),
                    sensor_data.get('analog_value'),
                    self._calculate_quality_score(sensor_data)
                ))
                
                # Обновление метаданных устройства
                self._update_device_metadata(device_id, conn)
                
                conn.commit()
                print(f"✅ Данные успешно сохранены для устройства: {device_id}")
                return True
                
        except sqlite3.Error as e:
            print(f"❌ Ошибка сохранения данных: {e}")
            return False
    
    def _validate_sensor_data(self, data: Dict) -> bool:
        """Валидация данных датчиков"""
        required_fields = ['temperature', 'humidity']
        
        for field in required_fields:
            if field not in data or data[field] is None:
                print(f"❌ Отсутствует обязательное поле: {field}")
                return False
        
        # Проверка диапазонов значений
        if not (-50 <= data.get('temperature', 0) <= 100):
            print("❌ Температура вне допустимого диапазона")
            return False
            
        if not (0 <= data.get('humidity', 0) <= 100):
            print("❌ Влажность вне допустимого диапазона")
            return False
            
        return True
    
    def _calculate_quality_score(self, data: Dict) -> int:
        """Расчет показателя качества данных"""
        score = 100
        
        # Штраф за отсутствующие данные
        if data.get('pressure') is None:
            score -= 10
        if data.get('analog_value') is None:
            score -= 5
            
        return max(score, 0)
    
    def _update_device_metadata(self, device_id: str, conn: sqlite3.Connection) -> None:
        """Обновление метаданных устройства"""
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO device_metadata 
            (device_id, last_seen, is_active)
            VALUES (?, ?, TRUE)
        ''', (device_id, datetime.now()))
    
    def get_recent_readings(self, device_id: str, limit: int = 10) -> List[Dict]:
        """Получение последних показаний устройства"""
        try:
            with sqlite3.connect(self.database_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM sensor_readings 
                    WHERE device_id = ? 
                    ORDER BY created_at DESC 
                    LIMIT ?
                ''', (device_id, limit))
                
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
                
        except sqlite3.Error as e:
            print(f"❌ Ошибка получения данных: {e}")
            return []
    
    def generate_report(self) -> Dict:
        """Генерация отчета о работе системы"""
        try:
            with sqlite3.connect(self.database_path) as conn:
                cursor = conn.cursor()
                
                # Статистика по устройствам
                cursor.execute('''
                    SELECT 
                        COUNT(DISTINCT device_id) as active_devices,
                        COUNT(*) as total_readings,
                        AVG(temperature) as avg_temperature,
                        AVG(humidity) as avg_humidity,
                        MAX(created_at) as last_reading
                    FROM sensor_readings 
                    WHERE created_at >= datetime('now', '-1 day')
                ''')
                
                stats = dict(cursor.fetchone())
                return {
                    'status': 'success',
                    'timestamp': datetime.now().isoformat(),
                    'statistics': stats
                }
                
        except sqlite3.Error as e:
            return {
                'status': 'error',
                'error': str(e)
            }


# Демонстрация работы системы
def demonstrate_system():
    """Демонстрация всех возможностей системы"""
    print("🚀 Демонстрация системы сбора данных DeepSeek")
    print("=" * 50)
    
    # Создание экземпляра системы
    system = DataCollectionSystem()
    
    # Тестовые данные
    test_devices = [
        {
            'device_id': 'MCU_ALPHA_001',
            'sensor_data': {
                'temperature': 23.5,
                'humidity': 65.0,
                'pressure': 1013.25,
                'analog_value': 512
            }
        },
        {
            'device_id': 'MCU_BETA_002', 
            'sensor_data': {
                'temperature': 25.1,
                'humidity': 58.5,
                'pressure': None,  # Тестирование обработки NULL
                'analog_value': 489
            }
        }
    ]
    
    # Сохранение тестовых данных
    for device in test_devices:
        success = system.save_sensor_data(
            device['device_id'], 
            device['sensor_data']
        )
        
        if success:
            print(f"✅ Устройство {device['device_id']}: данные сохранены")
        else:
            print(f"❌ Устройство {device['device_id']}: ошибка сохранения")
    
    # Генерация отчета
    report = system.generate_report()
    print("\n📊 Отчет о работе системы:")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    demonstrate_system()