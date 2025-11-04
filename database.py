import sqlite3
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from kivymd.toast import toast
import json
from kivy.utils import platform

# Импортируем менеджер бэкапов
try:
    from backup_manager import backup_manager
except ImportError:
    # Заглушка на случай отсутствия модуля
    class BackupManagerStub:
        def create_auto_backup(self, *args, **kwargs):
            pass
    backup_manager = BackupManagerStub()

def execute_with_connection(func):
    """Декоратор для автоматического управления соединением"""
    def wrapper(self, *args, **kwargs):
        try:
            if not self.connect():
                return None
            result = func(self, *args, **kwargs)
            self.conn.commit()
            return result
        except sqlite3.Error as e:
            print(f"Ошибка БД в {func.__name__}: {e}")
            if self.conn:
                self.conn.rollback()
            toast(f"Ошибка БД: {str(e)}")
            return None
        except Exception as e:
            print(f"Неожиданная ошибка в {func.__name__}: {e}")
            if self.conn:
                self.conn.rollback()
            return None
        finally:
            self.disconnect()
    return wrapper

class Database:
    def __init__(self, db_path: str = None):
        # АВТОМАТИЧЕСКОЕ ОПРЕДЕЛЕНИЕ ПУТИ ДЛЯ ANDROID
        if db_path is None:
            if platform == 'android':
                from android.storage import primary_external_storage_path
                base_path = primary_external_storage_path()
                self.db_path = os.path.join(base_path, "MyWorkApp", "work_app.db")
                
                # Создаем папку приложения если не существует
                os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
                print(f"Android путь БД: {self.db_path}")
            else:
                self.db_path = "work_app.db"
                print(f"Desktop путь БД: {self.db_path}")
        else:
            self.db_path = db_path
        
        self.conn = None
        self.cursor = None
        self.init_db()
    
    def connect(self) -> bool:
        """Подключение к базе данных с обработкой ошибок"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
            
            # Включаем foreign keys и CASCADE удаление
            self.cursor.execute("PRAGMA foreign_keys = ON")
            return True
            
        except sqlite3.Error as e:
            print(f"Ошибка подключения к БД: {e}")
            toast(f"Ошибка БД: {str(e)}")
            return False
    
    def disconnect(self):
        """Закрытие соединения с БД"""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None

    # ===== СТАРЫЕ МЕТОДЫ ДЛЯ СОВМЕСТИМОСТИ =====
    
    def execute_query(self, query, params=()):
        """Старый метод для совместимости - выполнение запроса"""
        try:
            if not self.connect():
                return []
            self.cursor.execute(query, params)
            self.conn.commit()
            result = self.cursor.fetchall()
            return [dict(row) for row in result] if result else []
        except Exception as e:
            print(f"Database error: {e}")
            if self.conn:
                self.conn.rollback()
            return []
        finally:
            self.disconnect()
    
    def execute_query_dict(self, query, params=()):
        """Старый метод для совместимости - выполнение запроса с возвратом словарей"""
        return self.execute_query(query, params)
    
    # ===== КОНЕЦ СТАРЫХ МЕТОДОВ =====
    
    def init_db(self):
        """Инициализация базы данных - создание таблиц"""
        if not self.connect():
            return
        
        try:
            # Таблица настроек приложения
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS app_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    setting_key TEXT NOT NULL UNIQUE,
                    setting_value TEXT,
                    setting_type TEXT DEFAULT 'string',
                    description TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица объектов
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS objects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица видов работ
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS work_types (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    price REAL NOT NULL DEFAULT 0,
                    unit TEXT NOT NULL DEFAULT 'шт',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица склада
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS inventory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    quantity REAL NOT NULL DEFAULT 0,
                    unit TEXT NOT NULL DEFAULT 'шт',
                    min_quantity REAL DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица периодов
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS periods (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_date TEXT NOT NULL,
                    end_date TEXT,
                    is_closed INTEGER DEFAULT 0,
                    name TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица рабочих дней
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS work_days (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    period_id INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    object_name TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (period_id) REFERENCES periods (id) ON DELETE CASCADE
                )
            ''')
            
            # Таблица выполненных работ
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS work_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    work_day_id INTEGER NOT NULL,
                    work_type_id INTEGER NOT NULL,
                    quantity REAL NOT NULL DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (work_day_id) REFERENCES work_days (id) ON DELETE CASCADE,
                    FOREIGN KEY (work_type_id) REFERENCES work_types (id),
                    CHECK (quantity >= 0)
                )
            ''')
            
            # Таблица учета расходов
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    name TEXT NOT NULL,
                    amount REAL NOT NULL DEFAULT 0,
                    is_compensated INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    CHECK (amount >= 0)
                )
            ''')
            
            # Инициализация настроек по умолчанию
            self.init_default_settings()
            
            self.conn.commit()
            print("База данных успешно инициализирована")
            
        except sqlite3.Error as e:
            print(f"Ошибка инициализации БД: {e}")
            toast(f"Ошибка инициализации БД: {str(e)}")
        finally:
            self.disconnect()
    
    def init_default_settings(self):
        """Инициализация настроек по умолчанию"""
        default_settings = [
            # Настройки темы
            ('theme_style', 'Light', 'string', 'Стиль темы (Light/Dark)'),
            ('primary_color', 'Blue', 'string', 'Основной цвет темы'),
            ('accent_color', 'Amber', 'string', 'Акцентный цвет'),
            
            # Настройки расчета зарплаты
            ('salary_base', '40000', 'float', 'Базовый оклад за период'),
            ('salary_threshold', '40000', 'float', 'Порог для премиальной части'),
            ('salary_multiplier', '2', 'float', 'Множитель превышения порога'),
            ('daily_rate', '1818', 'float', 'Обязательная ставка за день'),
            
            # Настройки интерфейса
            ('font_size', 'medium', 'string', 'Размер шрифта (small/medium/large)'),
            ('compact_mode', '0', 'bool', 'Компактный режим'),
            ('auto_backup', '1', 'bool', 'Автоматическое резервное копирование'),
            ('backup_interval', '7', 'int', 'Интервал авто-бэкапов (дни)'),
            
            # Настройки единиц измерения
            ('default_unit', 'шт', 'string', 'Единица измерения по умолчанию'),
            ('date_format', 'dd.mm.yyyy', 'string', 'Формат даты'),
            
            # Настройки уведомлений
            ('notify_period_end', '1', 'bool', 'Уведомлять о конце периода'),
            ('notify_low_stock', '1', 'bool', 'Уведомлять о низких остатках'),
        ]
        
        for key, value, value_type, description in default_settings:
            self.cursor.execute('''
                INSERT OR IGNORE INTO app_settings (setting_key, setting_value, setting_type, description)
                VALUES (?, ?, ?, ?)
            ''', (key, value, value_type, description))
    
    # ===== МЕТОДЫ ДЛЯ НАСТРОЕК =====
    
    @execute_with_connection
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Получить значение настройки"""
        self.cursor.execute("SELECT setting_value, setting_type FROM app_settings WHERE setting_key = ?", (key,))
        result = self.cursor.fetchone()
        
        if not result:
            return default
        
        value = result['setting_value']
        value_type = result['setting_type']
        
        # Преобразуем значение в правильный тип
        if value_type == 'int':
            return int(value) if value else default
        elif value_type == 'float':
            return float(value) if value else default
        elif value_type == 'bool':
            return bool(int(value)) if value else default
        elif value_type == 'json':
            return json.loads(value) if value else default
        else:  # string
            return value if value else default
    
    @execute_with_connection
    def set_setting(self, key: str, value: Any, value_type: str = 'string') -> bool:
        """Установить значение настройки"""
        try:
            # Преобразуем значение в строку для хранения
            if value_type == 'json':
                str_value = json.dumps(value, ensure_ascii=False)
            else:
                str_value = str(value)
            
            self.cursor.execute('''
                INSERT OR REPLACE INTO app_settings (setting_key, setting_value, setting_type, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ''', (key, str_value, value_type))
            return True
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def get_all_settings(self) -> Dict[str, Any]:
        """Получить все настройки"""
        self.cursor.execute("SELECT setting_key, setting_value, setting_type FROM app_settings")
        settings = {}
        
        for row in self.cursor.fetchall():
            key = row['setting_key']
            value = row['setting_value']
            value_type = row['setting_type']
            
            # Преобразуем значение в правильный тип
            if value_type == 'int':
                settings[key] = int(value) if value else 0
            elif value_type == 'float':
                settings[key] = float(value) if value else 0.0
            elif value_type == 'bool':
                settings[key] = bool(int(value)) if value else False
            elif value_type == 'json':
                settings[key] = json.loads(value) if value else {}
            else:  # string
                settings[key] = value if value else ""
        
        return settings
    
    @execute_with_connection
    def reset_settings(self) -> bool:
        """Сброс настроек к значениям по умолчанию"""
        try:
            self.cursor.execute("DELETE FROM app_settings")
            self.init_default_settings()
            return True
        except sqlite3.Error:
            return False

    # ===== МЕТОДЫ ДЛЯ ОБЪЕКТОВ =====
    
    @execute_with_connection
    def get_all_objects(self) -> List[Dict]:
        """Получить все объекты"""
        self.cursor.execute("SELECT * FROM objects ORDER BY name")
        return [dict(row) for row in self.cursor.fetchall()]
    
    @execute_with_connection
    def get_object_by_name(self, name: str) -> Optional[Dict]:
        """Получить объект по названию"""
        self.cursor.execute("SELECT * FROM objects WHERE name = ?", (name,))
        result = self.cursor.fetchone()
        return dict(result) if result else None
    
    @execute_with_connection
    def create_object(self, name: str) -> Optional[Dict]:
        """Создать новый объект"""
        try:
            self.cursor.execute("INSERT INTO objects (name) VALUES (?)", (name,))
            return self.get_object_by_name(name)
        except sqlite3.IntegrityError:
            # Объект уже существует
            return self.get_object_by_name(name)
    
    @execute_with_connection
    def delete_object(self, object_id: int) -> bool:
        """Удалить объект"""
        try:
            self.cursor.execute("DELETE FROM objects WHERE id = ?", (object_id,))
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    # ===== МЕТОДЫ ДЛЯ ВИДОВ РАБОТ =====
    
    @execute_with_connection
    def get_work_types(self) -> List[Dict]:
        """Получить все виды работ"""
        self.cursor.execute("SELECT * FROM work_types ORDER BY name")
        return [dict(row) for row in self.cursor.fetchall()]
    
    @execute_with_connection
    def get_work_type_by_id(self, work_type_id: int) -> Optional[Dict]:
        """Получить вид работы по ID"""
        self.cursor.execute("SELECT * FROM work_types WHERE id = ?", (work_type_id,))
        result = self.cursor.fetchone()
        return dict(result) if result else None
    
    @execute_with_connection
    def get_work_type_by_name(self, work_name: str) -> Optional[Dict]:
        """Найти вид работ по названию"""
        self.cursor.execute("SELECT * FROM work_types WHERE name = ?", (work_name,))
        result = self.cursor.fetchone()
        return dict(result) if result else None
    
    @execute_with_connection
    def create_work_type(self, name: str, price: float = 0, unit: str = "шт") -> Optional[Dict]:
        """Создать новый вид работ"""
        try:
            self.cursor.execute(
                "INSERT INTO work_types (name, price, unit) VALUES (?, ?, ?)",
                (name, price, unit)
            )
            return self.get_work_type_by_name(name)
        except sqlite3.IntegrityError:
            # Вид работ уже существует
            return self.get_work_type_by_name(name)
    
    @execute_with_connection
    def create_work_type_if_not_exists(self, work_name: str, unit: str = "шт") -> Optional[int]:
        """Создает новый вид работ если не существует (без цены)"""
        work_type = self.get_work_type_by_name(work_name)
        if work_type:
            return work_type['id']
        
        new_work_type = self.create_work_type(work_name, 0, unit)
        return new_work_type['id'] if new_work_type else None
    
    @execute_with_connection
    def update_work_type(self, work_type_id: int, name: str, price: float, unit: str) -> bool:
        """Обновить вид работ"""
        try:
            self.cursor.execute(
                "UPDATE work_types SET name = ?, price = ?, unit = ? WHERE id = ?",
                (name, price, unit, work_type_id)
            )
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def delete_work_type(self, work_type_id: int) -> bool:
        """Удалить вид работ"""
        try:
            self.cursor.execute("DELETE FROM work_types WHERE id = ?", (work_type_id,))
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def import_work_types_bulk(self, work_types_data: List[Dict]) -> Dict[str, int]:
        """Массовый импорт видов работ с проверкой на дубликаты"""
        imported_count = 0
        skipped_count = 0
        updated_count = 0
        
        sorted_work_types = sorted(work_types_data, key=lambda x: x['name'])
        
        for work_type in sorted_work_types:
            name = work_type['name']
            price = work_type.get('price', 0)
            unit = work_type.get('unit', 'шт')
            
            existing = self.get_work_type_by_name(name)
            
            if not existing:
                # Добавляем новый вид работ
                self.cursor.execute(
                    "INSERT INTO work_types (name, price, unit) VALUES (?, ?, ?)",
                    (name, price, unit)
                )
                imported_count += 1
            else:
                # Обновляем существующий
                self.cursor.execute(
                    "UPDATE work_types SET price = ?, unit = ? WHERE name = ?",
                    (price, unit, name)
                )
                if self.cursor.rowcount > 0:
                    updated_count += 1
                skipped_count += 1
        
        return {
            'imported': imported_count,
            'updated': updated_count,
            'skipped': skipped_count,
            'total': len(work_types_data)
        }
    
    # ===== МЕТОДЫ ДЛЯ ПЕРИОДОВ =====
    
    @execute_with_connection
    def create_period(self, start_date: str, end_date: str = None, name: str = None) -> Optional[int]:
        """Создать новый период"""
        if end_date is None:
            # Автоматически определяем конец месяца
            start = datetime.strptime(start_date, "%Y-%m-%d")
            if start.month == 12:
                end_date = start.replace(year=start.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                end_date = start.replace(month=start.month + 1, day=1) - timedelta(days=1)
            end_date = end_date.strftime("%Y-%m-%d")
        
        if not name:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            name = f"Период {start_dt.strftime('%d.%m.%Y')} - {end_dt.strftime('%d.%m.%Y')}"
        
        try:
            # Проверяем пересечение периодов
            overlapping = self.check_period_overlap(start_date, end_date)
            if overlapping:
                toast("Период пересекается с существующим!")
                return None
            
            self.cursor.execute(
                "INSERT INTO periods (start_date, end_date, name) VALUES (?, ?, ?)",
                (start_date, end_date, name)
            )
            return self.cursor.lastrowid
            
        except sqlite3.Error as e:
            print(f"Ошибка создания периода: {e}")
            return None
    
    @execute_with_connection
    def get_current_period(self) -> Optional[Dict]:
        """Получить текущий открытый период"""
        self.cursor.execute(
            "SELECT * FROM periods WHERE is_closed = 0 ORDER BY start_date DESC LIMIT 1"
        )
        result = self.cursor.fetchone()
        return dict(result) if result else None
    
    @execute_with_connection
    def get_period_by_id(self, period_id: int) -> Optional[Dict]:
        """Получить период по ID"""
        self.cursor.execute("SELECT * FROM periods WHERE id = ?", (period_id,))
        result = self.cursor.fetchone()
        return dict(result) if result else None
    
    @execute_with_connection
    def get_closed_periods(self) -> List[Dict]:
        """Получить все закрытые периоды"""
        self.cursor.execute(
            "SELECT * FROM periods WHERE is_closed = 1 ORDER BY start_date DESC"
        )
        return [dict(row) for row in self.cursor.fetchall()]
    
    @execute_with_connection
    def check_period_overlap(self, start_date: str, end_date: str) -> bool:
        """Проверяет, пересекается ли новый период с существующими"""
        self.cursor.execute('''
            SELECT COUNT(*) as count FROM periods 
            WHERE (start_date <= ? AND end_date >= ?) 
               OR (start_date <= ? AND end_date >= ?)
               OR (? <= start_date AND ? >= end_date)
        ''', (end_date, start_date, start_date, end_date, start_date, end_date))
        
        result = self.cursor.fetchone()
        return result['count'] > 0 if result else False
    
    @execute_with_connection
    def close_period(self, period_id: int, end_date: str = None) -> bool:
        """Закрыть период"""
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")
        
        try:
            self.cursor.execute(
                "UPDATE periods SET end_date = ?, is_closed = 1 WHERE id = ?",
                (end_date, period_id)
            )
            
            if self.cursor.rowcount > 0:
                # Создаем автоматический бэкап
                try:
                    backup_manager.create_auto_backup(period_id)
                except Exception as e:
                    print(f"Ошибка создания авто-бэкапа: {e}")
                return True
            return False
            
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def reopen_period(self, period_id: int) -> bool:
        """Открыть закрытый период для редактирования"""
        try:
            self.cursor.execute(
                "UPDATE periods SET is_closed = 0 WHERE id = ?",
                (period_id,)
            )
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def delete_period(self, period_id: int) -> bool:
        """Удаляет период и все связанные с ним данные"""
        try:
            print(f"Начинаем удаление периода {period_id}")
            
            # 1. Сначала находим все work_days для этого периода
            self.cursor.execute('SELECT id FROM work_days WHERE period_id = ?', (period_id,))
            work_day_ids = [row['id'] for row in self.cursor.fetchall()]
            print(f"Найдено рабочих дней: {len(work_day_ids)}")
            
            if work_day_ids:
                # 2. Удаляем work_entries для найденных work_days
                placeholders = ','.join('?' * len(work_day_ids))
                delete_entries_query = f'DELETE FROM work_entries WHERE work_day_id IN ({placeholders})'
                self.cursor.execute(delete_entries_query, work_day_ids)
                print(f"Удалено записей работ: {self.cursor.rowcount}")
            
            # 3. Удаляем work_days периода
            self.cursor.execute('DELETE FROM work_days WHERE period_id = ?', (period_id,))
            work_days_deleted = self.cursor.rowcount
            print(f"Удалено рабочих дней: {work_days_deleted}")
            
            # 4. Удаляем сам период
            self.cursor.execute('DELETE FROM periods WHERE id = ?', (period_id,))
            periods_deleted = self.cursor.rowcount
            print(f"Удалено периодов: {periods_deleted}")
            
            self.conn.commit()
            
            success = periods_deleted > 0
            print(f"Удаление периода {period_id}: {'УСПЕХ' if success else 'НЕ УДАЛЕНО'}")
            return success
            
        except Exception as e:
            print(f"Ошибка при удалении периода {period_id}: {e}")
            if self.conn:
                self.conn.rollback()
            return False
    
    # ===== МЕТОДЫ ДЛЯ РАБОЧИХ ДНЕЙ И РАБОТ =====
    
    @execute_with_connection
    def get_work_day(self, period_id: int, date: str, object_name: str = None) -> Optional[Dict]:
        """Получить рабочий день по дате и объекту"""
        if object_name:
            self.cursor.execute(
                "SELECT * FROM work_days WHERE period_id = ? AND date = ? AND object_name = ?",
                (period_id, date, object_name)
            )
        else:
            self.cursor.execute(
                "SELECT * FROM work_days WHERE period_id = ? AND date = ?",
                (period_id, date)
            )
        result = self.cursor.fetchone()
        return dict(result) if result else None
    
    @execute_with_connection
    def create_work_day(self, period_id: int, date: str, object_name: str) -> Optional[Dict]:
        """Создать рабочий день"""
        try:
            # Проверяем, есть ли уже такой рабочий день
            existing = self.get_work_day(period_id, date, object_name)
            if existing:
                return existing
            
            self.cursor.execute(
                "INSERT INTO work_days (period_id, date, object_name) VALUES (?, ?, ?)",
                (period_id, date, object_name)
            )
            return self.get_work_day(period_id, date, object_name)
            
        except sqlite3.Error:
            return None
    
    @execute_with_connection
    def get_work_days_by_date(self, period_id: int, date: str) -> List[Dict]:
        """Получить рабочие дни по дате для периода"""
        self.cursor.execute(
            "SELECT * FROM work_days WHERE period_id = ? AND date = ?",
            (period_id, date)
        )
        return [dict(row) for row in self.cursor.fetchall()]
    
    @execute_with_connection
    def get_work_entries(self, work_day_id: int) -> List[Dict]:
        """Получить работы за день"""
        self.cursor.execute('''
            SELECT we.*, wt.name as work_type_name, wt.price, wt.unit, 
                   (we.quantity * wt.price) as total
            FROM work_entries we 
            JOIN work_types wt ON we.work_type_id = wt.id 
            WHERE we.work_day_id = ?
        ''', (work_day_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    @execute_with_connection
    def add_work_entry(self, work_day_id: int, work_type_id: int, quantity: float) -> bool:
        """Добавить работу"""
        try:
            self.cursor.execute(
                "INSERT INTO work_entries (work_day_id, work_type_id, quantity) VALUES (?, ?, ?)",
                (work_day_id, work_type_id, quantity)
            )
            return True
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def update_work_quantity(self, work_entry_id: int, new_quantity: float) -> bool:
        """Обновляет количество в существующей работе"""
        try:
            self.cursor.execute(
                "UPDATE work_entries SET quantity = ? WHERE id = ?",
                (new_quantity, work_entry_id)
            )
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def delete_work_entry(self, work_entry_id: int) -> bool:
        """Удалить работу"""
        try:
            self.cursor.execute("DELETE FROM work_entries WHERE id = ?", (work_entry_id,))
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def get_work_entry_by_id(self, work_entry_id: int) -> Optional[Dict]:
        """Получить работу по ID"""
        self.cursor.execute('''
            SELECT we.*, wt.name as work_type_name, wt.price, wt.unit,
                   (we.quantity * wt.price) as total,
                   wd.object_name, wd.date
            FROM work_entries we
            JOIN work_types wt ON we.work_type_id = wt.id
            JOIN work_days wd ON we.work_day_id = wd.id
            WHERE we.id = ?
        ''', (work_entry_id,))
        result = self.cursor.fetchone()
        return dict(result) if result else None
    
    @execute_with_connection
    def add_work_to_period(self, period_id: int, object_name: str, work_type_id: int, quantity: float, date: str) -> bool:
        """Добавляет работу в период"""
        try:
            # Создаем или получаем рабочий день
            work_day = self.create_work_day(period_id, date, object_name)
            if not work_day:
                return False
            
            # Добавляем работу
            return self.add_work_entry(work_day['id'], work_type_id, quantity)
            
        except sqlite3.Error:
            return False
    
    # ===== МЕТОДЫ ДЛЯ РАСЧЕТОВ И ОТЧЕТОВ =====
    
    def get_day_summary(self, period_id: int, date: str) -> tuple:
        """Получить сумму, цвет и оценку для дня"""
        work_days = self.get_work_days_by_date(period_id, date)
        
        if not work_days:
            return 0, "default", "Нет работ", [0.95, 0.95, 0.95, 1]
        
        total = 0
        for work_day in work_days:
            works = self.get_work_entries(work_day['id'])
            total += sum(work['quantity'] * work['price'] for work in works)
        
        # Определяем цвет и текст по сумме
        if total < 3500:
            return total, "red", "Плохо поработали", [1, 0.7, 0.7, 0.8]
        elif total < 4600:
            return total, "orange", "Можно было лучше", [1, 0.8, 0.6, 0.8]
        elif total < 5500:
            return total, "green", "Не плохо", [0.7, 0.9, 0.7, 0.8]
        else:
            return total, "gold", "Отлично поработали!", [1, 0.9, 0.3, 0.9]
    
    @execute_with_connection
    def get_period_works(self, period_id: int) -> List[Dict]:
        """Получить все работы за период"""
        self.cursor.execute('''
            SELECT wd.date, wd.object_name, we.quantity, wt.name as work_type_name, 
                   wt.price, wt.unit, (we.quantity * wt.price) as total,
                   we.id as work_entry_id
            FROM work_days wd
            JOIN work_entries we ON wd.id = we.work_day_id
            JOIN work_types wt ON we.work_type_id = wt.id
            WHERE wd.period_id = ?
            ORDER BY wd.date, wd.object_name
        ''', (period_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_period_summary(self, period_id: int) -> Dict[str, Any]:
        """Получить сводку по периоду"""
        works = self.get_period_works(period_id)
        total_amount = sum(work['total'] for work in works)
        
        # Подсчет рабочих дней (уникальные даты)
        work_days = len(set(work['date'] for work in works))
        
        return {
            'total_amount': total_amount,
            'work_days': work_days,
            'total_works': len(works)
        }
    
    def calculate_salary(self, period_id: int) -> Dict[str, float]:
        """Расчет зарплаты по новой формуле с окладной частью"""
        summary = self.get_period_summary(period_id)
        
        total_amount = summary['total_amount']
        work_days = summary['work_days']
        
        # ИСПОЛЬЗУЕМ НАСТРОЙКИ ИЗ БАЗЫ ДАННЫХ
        salary_base = self.get_setting('salary_base', 40000)  # Окладная часть за период
        threshold = self.get_setting('salary_threshold', 40000)    # Порог для премиальной части
        multiplier = self.get_setting('salary_multiplier', 2)      # Множитель превышения
        
        # Базовая сметная часть (50% от общей суммы работ)
        base_salary_part = total_amount / 2
        
        # Корректировка сметной части
        if base_salary_part > threshold:
            excess = base_salary_part - threshold
            final_salary_part = threshold + (excess * multiplier)
        else:
            final_salary_part = base_salary_part
        
        # Итог на человека (окладная часть + сметная часть)
        total_per_person = salary_base + final_salary_part
        
        return {
            'total_amount': total_amount,
            'work_days': work_days,
            'salary_base': salary_base,           # Окладная часть
            'base_salary_part': base_salary_part, # Базовая сметная часть (50%)
            'final_salary_part': final_salary_part, # Итоговая сметная часть с учетом порога
            'total_per_person': total_per_person, # Итого на человека
            'total_for_both': total_per_person * 2  # Итого на двоих
        }
    
    # ===== МЕТОДЫ ДЛЯ РАСХОДОВ =====
    
    @execute_with_connection
    def add_expense(self, date: str, name: str, amount: float, is_compensated: bool = False) -> bool:
        """Добавление расхода"""
        try:
            self.cursor.execute('''
                INSERT INTO expenses (date, name, amount, is_compensated)
                VALUES (?, ?, ?, ?)
            ''', (date, name, amount, 1 if is_compensated else 0))
            return True
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def get_all_expenses(self) -> List[Dict]:
        """Получение всех расходов"""
        self.cursor.execute('''
            SELECT * FROM expenses 
            ORDER BY date DESC, id DESC
        ''')
        return [dict(row) for row in self.cursor.fetchall()]
    
    @execute_with_connection
    def update_expense(self, expense_id: int, date: str, name: str, amount: float, is_compensated: bool) -> bool:
        """Обновление расхода"""
        try:
            self.cursor.execute('''
                UPDATE expenses 
                SET date = ?, name = ?, amount = ?, is_compensated = ?
                WHERE id = ?
            ''', (date, name, amount, 1 if is_compensated else 0, expense_id))
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def delete_expense(self, expense_id: int) -> bool:
        """Удаление расхода"""
        try:
            self.cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def toggle_expense_compensation(self, expense_id: int) -> bool:
        """Переключение статуса компенсации"""
        try:
            # Сначала получаем текущее состояние
            self.cursor.execute('SELECT is_compensated FROM expenses WHERE id = ?', (expense_id,))
            result = self.cursor.fetchone()
            
            if result:
                current_status = result['is_compensated']
                new_status = 0 if current_status else 1
                
                # Обновляем статус
                self.cursor.execute('''
                    UPDATE expenses 
                    SET is_compensated = ?
                    WHERE id = ?
                ''', (new_status, expense_id))
                return True
            return False
            
        except sqlite3.Error:
            return False
    
    # ===== МЕТОДЫ ДЛЯ СКЛАДА =====
    
    @execute_with_connection
    def get_inventory_items(self) -> List[Dict]:
        """Получить все позиции склада"""
        self.cursor.execute("SELECT * FROM inventory ORDER BY name")
        return [dict(row) for row in self.cursor.fetchall()]
    
    @execute_with_connection
    def add_inventory_item(self, name: str, quantity: float, unit: str = "шт", min_quantity: float = 0) -> bool:
        """Добавить позицию на склад"""
        try:
            self.cursor.execute('''
                INSERT INTO inventory (name, quantity, unit, min_quantity)
                VALUES (?, ?, ?, ?)
            ''', (name, quantity, unit, min_quantity))
            return True
        except sqlite3.IntegrityError:
            # Позиция уже существует - обновляем количество
            return self.update_inventory_quantity(name, quantity)
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def update_inventory_quantity(self, name: str, new_quantity: float) -> bool:
        """Обновить количество на складе"""
        try:
            self.cursor.execute(
                "UPDATE inventory SET quantity = ? WHERE name = ?",
                (new_quantity, name)
            )
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False
    
    @execute_with_connection
    def delete_inventory_item(self, item_id: int) -> bool:
        """Удалить позицию со склада"""
        try:
            self.cursor.execute("DELETE FROM inventory WHERE id = ?", (item_id,))
            return self.cursor.rowcount > 0
        except sqlite3.Error:
            return False

# Создаем глобальный экземпляр базы данных
db = Database()