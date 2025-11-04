import json
import sqlite3
import os
from datetime import datetime
from pathlib import Path
import shutil
from kivymd.toast import toast
from kivy.utils import platform

class BackupManager:
    def __init__(self, db_path="work_app.db"):
        self.db_path = db_path
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)
    
    def export_backup_file(self, backup_path, export_folder=None):
        """Экспорт файла бэкапа в выбранную папку (кроссплатформенный)"""
        try:
            if export_folder is None:
                # Используем домашнюю директорию по умолчанию
                export_folder = Path.home() / "Downloads"
                export_folder.mkdir(exist_ok=True)
            
            export_folder = Path(export_folder)
            backup_file = Path(backup_path)
            destination = export_folder / backup_file.name
            
            # Копируем файл
            shutil.copy2(backup_path, destination)
            
            toast(f"Бэкап экспортирован в: {destination}")
            return str(destination)
            
        except Exception as e:
            toast(f"Ошибка экспорта: {str(e)}")
            return None
    
    def import_backup_file(self, file_path):
        """Импорт файла бэкапа из внешнего источника"""
        try:
            file_path = Path(file_path)
            
            # Проверяем существование файла
            if not file_path.exists():
                toast("Файл не существует!")
                return False
            
            # Проверяем расширение файла
            if file_path.suffix.lower() != '.json':
                toast("Ошибка: файл должен быть в формате JSON")
                return False
            
            # Проверяем структуру файла
            if not self.validate_backup_file(file_path):
                toast("Ошибка: неверный формат файла бэкапа")
                return False
            
            # Копируем файл в папку бэкапов
            destination = self.backup_dir / file_path.name
            
            # Если файл с таким именем уже существует, добавляем суффикс
            counter = 1
            original_name = destination.stem
            while destination.exists():
                destination = self.backup_dir / f"{original_name}_{counter}.json"
                counter += 1
            
            shutil.copy2(file_path, destination)
            
            toast(f"Бэкап импортирован: {destination.name}")
            return True
            
        except Exception as e:
            toast(f"Ошибка импорта: {str(e)}")
            return False
    
    def validate_backup_file(self, file_path):
        """Проверка валидности файла бэкапа"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Проверяем наличие метаданных
            if '_metadata' not in data:
                return False
            
            # Проверяем основные таблицы
            required_tables = ['work_types', 'periods', 'work_days', 'work_entries']
            for table in required_tables:
                if table not in data:
                    return False
            
            return True
            
        except Exception as e:
            print(f"Ошибка валидации файла: {e}")
            return False

    def export_database(self, file_path=None):
        """Экспорт всей БД в JSON файл"""
        try:
            if file_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                file_path = self.backup_dir / f"backup_{timestamp}.json"
            
            data = {}
            
            # Подключаемся к БД
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Получаем список всех таблиц
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            # Экспортируем каждую таблицу
            for table in tables:
                cursor.execute(f"SELECT * FROM {table}")
                rows = cursor.fetchall()
                data[table] = [dict(row) for row in rows]
            
            # Сохраняем метаданные
            data['_metadata'] = {
                'export_date': datetime.now().isoformat(),
                'tables_exported': tables,
                'version': '1.0',
                'total_tables': len(tables)
            }
            
            # Записываем в файл
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            conn.close()
            toast(f"Бэкап создан: {file_path.name}")
            return str(file_path)
            
        except Exception as e:
            toast(f"Ошибка экспорта: {str(e)}")
            return None
    
    def import_database(self, file_path):
        """Импорт данных из JSON файла"""
        try:
            # Читаем данные из файла
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Создаем резервную копию перед импортом
            backup_before_import = self.export_database()
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Импортируем данные для каждой таблицы
            for table_name, rows in data.items():
                if table_name.startswith('_'):  # Пропускаем метаданные
                    continue
                
                # Очищаем таблицу
                cursor.execute(f"DELETE FROM {table_name}")
                
                # Вставляем данные
                for row in rows:
                    columns = ', '.join(row.keys())
                    placeholders = ', '.join(['?' for _ in row])
                    values = list(row.values())
                    
                    query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
                    cursor.execute(query, values)
            
            conn.commit()
            conn.close()
            toast("Данные успешно импортированы!")
            return True
            
        except Exception as e:
            # Восстанавливаем из резервной копии при ошибке
            if 'backup_before_import' in locals():
                self.import_database(backup_before_import)
            toast(f"Ошибка импорта: {str(e)}")
            return False

    def import_database_optimized(self, file_path, batch_size=100):
        """Оптимизированный импорт с батчингом для больших файлов"""
        try:
            # Читаем данные из файла
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Создаем резервную копию перед импортом
            backup_before_import = self.export_database()
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Импортируем данные для каждой таблицы с батчингом
            for table_name, rows in data.items():
                if table_name.startswith('_'):  # Пропускаем метаданные
                    continue
                
                # Очищаем таблицу
                cursor.execute(f"DELETE FROM {table_name}")
                
                # Батчинг для больших таблиц
                for i in range(0, len(rows), batch_size):
                    batch = rows[i:i + batch_size]
                    for row in batch:
                        columns = ', '.join(row.keys())
                        placeholders = ', '.join(['?' for _ in row])
                        values = list(row.values())
                        
                        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
                        cursor.execute(query, values)
                    
                    conn.commit()  # Коммит после каждого батча
                    print(f"Импортировано {min(i + batch_size, len(rows))}/{len(rows)} записей в таблицу {table_name}")
            
            conn.close()
            toast("Данные успешно импортированы (оптимизированный метод)!")
            return True
            
        except Exception as e:
            # Восстанавливаем из резервной копии при ошибке
            if 'backup_before_import' in locals():
                self.import_database(backup_before_import)
            toast(f"Ошибка импорта: {str(e)}")
            return False
    
    def create_auto_backup(self, period_id=None):
        """Автоматическое создание бэкапа при закрытии периода"""
        try:
            if period_id:
                filename = f"auto_backup_period_{period_id}.json"
            else:
                filename = f"auto_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            file_path = self.backup_dir / filename
            return self.export_database(file_path)
            
        except Exception as e:
            print(f"Ошибка авто-бэкапа: {e}")
            return None
    
    def get_backup_files(self):
        """Получение списка всех бэкапов"""
        backup_files = []
        for file in self.backup_dir.glob("*.json"):
            stat = file.stat()
            backup_files.append({
                'name': file.name,
                'path': str(file),
                'size': stat.st_size,
                'date': datetime.fromtimestamp(stat.st_mtime),
                'readable_size': self._get_readable_size(stat.st_size)
            })
        
        # Сортируем по дате (новые сверху)
        backup_files.sort(key=lambda x: x['date'], reverse=True)
        return backup_files
    
    def _get_readable_size(self, size_bytes):
        """Конвертация размера в читаемый формат"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    def delete_backup(self, file_path):
        """Удаление бэкапа"""
        try:
            os.remove(file_path)
            toast("Бэкап удален")
            return True
        except Exception as e:
            toast(f"Ошибка удаления: {str(e)}")
            return False

# Глобальный экземпляр менеджера
backup_manager = BackupManager()