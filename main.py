# ДОБАВЛЕНО ДЛЯ УСПЕШНОЙ СБОРКИ ANDROID
import os
import sys

# Критически важно для сборки Kivy на Android
if hasattr(sys, '_MEIPASS'):
    # Мы в собранном приложении (PyInstaller/Android)
    os.environ['KIVY_NO_CONSOLELOG'] = '1'

from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivymd.app import MDApp
from kivy.utils import platform
import os
from typing import Any

# Импортируем наши экраны
from ui.main_screen import MainScreen
from ui.work_types_view import WorkTypesScreen
from ui.inventory_view import InventoryScreen
from ui.current_period_view import CurrentPeriodScreen
from ui.closed_periods_view import ClosedPeriodsScreen
from ui.expenses_view import ExpensesScreen
from ui.backup_view import BackupScreen
from ui.settings_view import SettingsScreen

class WindowManager(ScreenManager):
    pass

class MyWorkApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.settings = {}
        # Инициализируем пути для Android
        self.init_android_paths()
        self.load_settings()
    
    def init_android_paths(self):
        """Инициализация путей для Android"""
        if platform == 'android':
            try:
                from android.storage import primary_external_storage_path
                from android.permissions import request_permissions, Permission
                
                # Запрашиваем разрешения
                request_permissions([
                    Permission.WRITE_EXTERNAL_STORAGE,
                    Permission.READ_EXTERNAL_STORAGE
                ])
                
                # Устанавливаем базовый путь
                self.base_path = primary_external_storage_path()
                self.db_path = os.path.join(self.base_path, "MyWorkApp")
                
                # Создаем папку приложения если не существует
                if not os.path.exists(self.db_path):
                    os.makedirs(self.db_path)
                    
                print(f"Android paths initialized: {self.db_path}")
                    
            except Exception as e:
                print(f"Android initialization error: {e}")
                # Fallback пути для Android
                self.base_path = "/storage/emulated/0"
                self.db_path = os.path.join(self.base_path, "MyWorkApp")
                if not os.path.exists(self.db_path):
                    os.makedirs(self.db_path)
        else:
            self.base_path = os.getcwd()
            self.db_path = self.base_path
            print(f"Desktop path: {self.db_path}")
    
    def load_settings(self):
        """Загрузка настроек из базы данных"""
        try:
            # Импортируем здесь чтобы пути были уже инициализированы
            from database import db
            self.settings = db.get_all_settings()
            print("Настройки загружены:", self.settings)
        except Exception as e:
            print(f"Ошибка загрузки настроек: {e}")
            # Настройки по умолчанию
            self.settings = {
                'theme_style': 'Light',
                'primary_color': 'Blue',
                'accent_color': 'Amber',
                'font_size': 'medium'
            }
    
    def apply_settings(self):
        """Применение настроек к приложению"""
        try:
            # Применяем тему
            theme_style = self.settings.get('theme_style', 'Light')
            primary_color = self.settings.get('primary_color', 'Blue')
            accent_color = self.settings.get('accent_color', 'Amber')
            
            self.theme_cls.theme_style = theme_style
            self.theme_cls.primary_palette = primary_color
            self.theme_cls.accent_palette = accent_color
            
            print(f"Применены настройки: {theme_style}, {primary_color}, {accent_color}")
            
        except Exception as e:
            print(f"Ошибка применения настроек: {e}")
    
    def update_setting(self, key: str, value: Any):
        """Обновление настройки"""
        try:
            from database import db
            # Определяем тип настройки
            if isinstance(value, bool):
                value_type = 'bool'
            elif isinstance(value, int):
                value_type = 'int'
            elif isinstance(value, float):
                value_type = 'float'
            else:
                value_type = 'string'
            
            success = db.set_setting(key, value, value_type)
            if success:
                self.settings[key] = value
                self.apply_settings()  # Применяем изменения сразу
                return True
            return False
        except Exception as e:
            print(f"Ошибка обновления настройки: {e}")
            return False
    
    def build(self):
        # Применяем настройки при запуске
        self.apply_settings()
        
        # ДОБАВИМ ЛОГИРОВАНИЕ ДЛЯ ДИАГНОСТИКИ
        print("=== ЗАПУСК ПРИЛОЖЕНИЯ ===")
        print(f"Платформа: {platform}")
        print(f"Базовый путь: {self.base_path}")
        print(f"DB путь: {self.db_path}")
        print(f"Текущие настройки: {self.settings}")
        
        # Создаем менеджер экранов
        sm = WindowManager()
        
        # Добавляем экраны
        screens = [
            MainScreen(name="main"),
            WorkTypesScreen(name="work_types"),
            InventoryScreen(name="inventory"),
            CurrentPeriodScreen(name="current_period"),
            ClosedPeriodsScreen(name="closed_periods"),
            ExpensesScreen(name="expenses"),
            BackupScreen(name="backup"),
            SettingsScreen(name="settings")
        ]
        
        for screen in screens:
            sm.add_widget(screen)
            print(f"Добавлен экран: {screen.name}")
        
        print("=== ВСЕ ЭКРАНЫ ДОБАВЛЕНЫ ===")
        return sm

if __name__ == "__main__":
    MyWorkApp().run()