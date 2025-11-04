from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.list import MDList, OneLineListItem, OneLineAvatarIconListItem
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivy.uix.scrollview import ScrollView
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.toast import toast
import os
from pathlib import Path
import threading
from kivy.utils import platform
from kivy.clock import Clock

from backup_manager import backup_manager

Builder.load_string("""
<BackupScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "Управление бэкапами"
            elevation: 4
            left_action_items: [['arrow-left', lambda x: root.go_back()]]
            right_action_items: [['import', lambda x: root.show_import_dialog()]]
            md_bg_color: 0.2, 0.5, 0.8, 1
        
        ScrollView:
            MDBoxLayout:
                orientation: 'vertical'
                adaptive_height: True
                padding: "20dp"
                spacing: "20dp"
                
                MDBoxLayout:
                    orientation: 'horizontal'
                    adaptive_size: True
                    spacing: "10dp"
                    padding: "10dp"
                    
                    MDRaisedButton:
                        text: "Создать бэкап"
                        on_release: root.create_backup()
                        size_hint_x: None
                        width: "150dp"
                    
                    MDRaisedButton:
                        text: "Обновить список"
                        on_release: root.load_backups()
                        size_hint_x: None
                        width: "150dp"
                
                MDLabel:
                    text: "Доступные резервные копии:"
                    halign: 'center'
                    font_style: 'H6'
                    size_hint_y: None
                    height: self.texture_size[1]
                
                MDList:
                    id: backup_list

<ExportDialog>:
    orientation: "vertical"
    padding: "10dp"
    spacing: "10dp"
    size_hint_y: None
    height: "300dp"
    
    MDLabel:
        text: "Экспорт бэкапа"
        halign: 'center'
        font_style: 'H6'
    
    MDLabel:
        text: "Выберите способ экспорта:"
        halign: 'center'
        font_style: 'Body1'
        theme_text_color: 'Secondary'
        size_hint_y: None
        height: self.texture_size[1]
    
    MDRaisedButton:
        text: "📁 Экспорт в папку приложения"
        on_release: root.export_to_app_folder()
        size_hint_y: None
        height: "50dp"
    
    MDRaisedButton:
        text: "💾 Экспорт в другую папку"
        on_release: root.export_to_custom_folder()
        size_hint_y: None
        height: "50dp"
    
    MDLabel:
        id: export_status
        text: ""
        halign: 'center'
        font_style: 'Body2'
        theme_text_color: 'Hint'
        size_hint_y: None
        height: self.texture_size[1]

<ImportDialog>:
    orientation: "vertical"
    padding: "10dp"
    spacing: "10dp"
    size_hint_y: None
    height: "400dp"
    
    MDLabel:
        text: "Импорт бэкапа"
        halign: 'center'
        font_style: 'H6'
        size_hint_y: None
        height: self.texture_size[1]
    
    MDLabel:
        text: "Выберите способ импорта:"
        halign: 'center'
        font_style: 'Body1'
        theme_text_color: 'Secondary'
        size_hint_y: None
        height: self.texture_size[1]
    
    MDRaisedButton:
        text: "📁 Импорт из папки приложения"
        on_release: root.import_from_app_folder()
        size_hint_y: None
        height: "50dp"
    
    MDRaisedButton:
        text: "📲 Импорт из другой папки"
        on_release: root.import_from_custom_source()
        size_hint_y: None
        height: "50dp"
    
    MDLabel:
        id: import_status
        text: "Поместите файл бэкапа в папку 'backups_import'"
        halign: 'center'
        font_style: 'Body2'
        theme_text_color: 'Hint'
        size_hint_y: None
        height: self.texture_size[1]
    
    MDRaisedButton:
        text: "🔄 Обновить список файлов"
        on_release: root.scan_import_folder()
        size_hint_y: None
        height: "50dp"
    
    ScrollView:
        size_hint_y: 0.4
        
        MDList:
            id: import_file_list

<FileBrowserDialog>:
    orientation: "vertical"
    padding: "10dp"
    spacing: "10dp"
    size_hint_y: None
    height: "500dp"
    
    MDLabel:
        text: "Выберите файл"
        halign: 'center'
        font_style: 'H6'
    
    MDBoxLayout:
        orientation: 'horizontal'
        adaptive_size: True
        spacing: "10dp"
        
        MDRaisedButton:
            text: "🏠 Дом"
            on_release: root.load_directory("~")
            size_hint_x: None
            width: "80dp"
        
        MDRaisedButton:
            text: "📥 Загр"
            on_release: root.load_directory("~/Downloads")
            size_hint_x: None
            width: "80dp"
        
        MDRaisedButton:
            text: "💾 Текущ"
            on_release: root.load_directory(".")
            size_hint_x: None
            width: "80dp"
    
    MDLabel:
        id: current_path
        text: "/"
        halign: 'center'
        font_style: 'Body2'
        theme_text_color: 'Primary'
        size_hint_y: None
        height: self.texture_size[1]
    
    ScrollView:
        size_hint_y: 0.7
        
        MDList:
            id: file_list
    
    MDLabel:
        id: selected_file_info
        text: "Файл не выбран"
        halign: 'center'
        font_style: 'Body2'
        theme_text_color: 'Hint'
        size_hint_y: None
        height: self.texture_size[1]

<OptimizedImportDialog>:
    orientation: "vertical"
    padding: "10dp"
    spacing: "10dp"
    size_hint_y: None
    height: "250dp"
    
    MDLabel:
        text: "Оптимизированный импорт"
        halign: 'center'
        font_style: 'H6'
    
    MDLabel:
        text: "Для больших файлов рекомендуется использовать оптимизированный метод импорта с батчингом"
        halign: 'center'
        font_style: 'Body2'
        theme_text_color: 'Secondary'
        size_hint_y: None
        height: self.texture_size[1] * 2
    
    MDBoxLayout:
        orientation: 'horizontal'
        adaptive_size: True
        spacing: "10dp"
        
        MDRaisedButton:
            text: "⚡ Оптимизированный"
            on_release: root.use_optimized_import()
            size_hint_x: None
            width: "160dp"
        
        MDFlatButton:
            text: "🔄 Обычный"
            on_release: root.use_normal_import()
            size_hint_x: None
            width: "120dp"
    
    MDLabel:
        id: import_method_info
        text: "Выберите метод импорта"
        halign: 'center'
        font_style: 'Body2'
        theme_text_color: 'Hint'
        size_hint_y: None
        height: self.texture_size[1]
""")

def check_android_permissions():
    """Проверка и запрос разрешений для Android"""
    if platform != 'android':
        return True
        
    try:
        from android.permissions import request_permissions, Permission, check_permission
        
        permissions = [
            Permission.READ_EXTERNAL_STORAGE,
            Permission.WRITE_EXTERNAL_STORAGE
        ]
        
        # Проверяем есть ли уже разрешения
        has_permissions = all(check_permission(p) for p in permissions)
        
        if not has_permissions:
            request_permissions(permissions)
            # Даем время на получение разрешений
            import time
            time.sleep(2)
            
        return all(check_permission(p) for p in permissions)
        
    except ImportError:
        # Не Android платформа
        return True

class FileBrowserDialog(MDBoxLayout):
    def __init__(self, callback, **kwargs):
        super().__init__(**kwargs)
        self.callback = callback
        self.selected_file_path = None
        self.current_directory = str(Path.home())
        
    def on_pre_enter(self):
        self.load_directory(self.current_directory)
    
    def load_directory(self, path):
        """Загрузка содержимого папки (работает на всех платформах)"""
        try:
            if path == "~":
                path = str(Path.home())
            elif path == "~/Downloads":
                path = str(Path.home() / "Downloads")
            elif path == ".":
                path = str(Path.cwd())
            
            path = os.path.abspath(os.path.expanduser(path))
            
            if not os.path.exists(path) or not os.path.isdir(path):
                toast("Папка не существует!")
                return
            
            self.current_directory = path
            self.ids.current_path.text = path
            
            file_list = self.ids.file_list
            file_list.clear_widgets()
            
            # Кнопка "Назад"
            parent_dir = os.path.dirname(path)
            if parent_dir != path:
                parent_item = OneLineAvatarIconListItem(
                    text="📁 ... (Назад)",
                    on_release=lambda x: self.load_directory(parent_dir)
                )
                file_list.add_widget(parent_item)
            
            try:
                items = os.listdir(path)
                items.sort(key=lambda x: (not os.path.isdir(os.path.join(path, x)), x.lower()))
                
                for item in items:
                    item_path = os.path.join(path, item)
                    
                    if os.path.isdir(item_path):
                        list_item = OneLineAvatarIconListItem(
                            text=f"📁 {item}",
                            on_release=lambda x, p=item_path: self.load_directory(p)
                        )
                        file_list.add_widget(list_item)
                    else:
                        file_ext = os.path.splitext(item)[1].lower()
                        icon = "📄" if file_ext == '.json' else "📎"
                        
                        list_item = OneLineAvatarIconListItem(
                            text=f"{icon} {item}",
                            on_release=lambda x, p=item_path: self.select_file(p)
                        )
                        file_list.add_widget(list_item)
                        
            except (PermissionError, OSError):
                toast("Нет доступа к папке!")
                
        except Exception as e:
            toast(f"Ошибка: {str(e)}")
    
    def select_file(self, file_path):
        """Выбор файла"""
        if os.path.isfile(file_path):
            self.selected_file_path = file_path
            file_name = os.path.basename(file_path)
            self.ids.selected_file_info.text = f"✅ Выбран: {file_name}"
            toast(f"Выбран файл: {file_name}")
            
            # Автоматически подтверждаем выбор через 1 секунду
            Clock.schedule_once(lambda dt: self.confirm_selection(), 1)
    
    def confirm_selection(self):
        """Подтверждение выбора файла"""
        if self.selected_file_path and self.callback:
            self.callback(self.selected_file_path)

class OptimizedImportDialog(MDBoxLayout):
    def __init__(self, file_path, callback, **kwargs):
        super().__init__(**kwargs)
        self.file_path = file_path
        self.callback = callback
        self.use_optimized = False
        
    def use_optimized_import(self):
        """Использовать оптимизированный импорт"""
        self.use_optimized = True
        self.ids.import_method_info.text = "✅ Выбран оптимизированный метод (рекомендуется для больших файлов)"
        self._perform_import()
    
    def use_normal_import(self):
        """Использовать обычный импорт"""
        self.use_optimized = False
        self.ids.import_method_info.text = "✅ Выбран обычный метод"
        self._perform_import()
    
    def _perform_import(self):
        """Выполнение импорта выбранным методом"""
        if self.use_optimized:
            success = backup_manager.import_database_optimized(self.file_path)
        else:
            success = backup_manager.import_database(self.file_path)
        
        if success:
            toast("Данные успешно импортированы!")
        else:
            toast("Ошибка импорта бэкапа!")
        
        if self.callback:
            self.callback()

class ExportDialog(MDBoxLayout):
    def __init__(self, backup_path, callback, **kwargs):
        super().__init__(**kwargs)
        self.backup_path = backup_path
        self.callback = callback
        
    def export_to_app_folder(self):
        """Экспорт в специальную папку приложения"""
        try:
            export_dir = Path("exports")
            export_dir.mkdir(exist_ok=True)
            
            success = backup_manager.export_backup_file(self.backup_path, str(export_dir))
            if success:
                self.ids.export_status.text = "✅ Бэкап экспортирован в папку 'exports'"
                toast("Бэкап экспортирован в папку приложения!")
                if self.callback:
                    self.callback()
            else:
                self.ids.export_status.text = "❌ Ошибка экспорта"
        except Exception as e:
            toast(f"Ошибка: {str(e)}")
    
    def export_to_custom_folder(self):
        """Экспорт с выбором папки через файловый браузер"""
        file_browser = FileBrowserDialog(callback=self._perform_export)
        self.export_dialog = MDDialog(
            title="Выберите папку для экспорта",
            type="custom",
            content_cls=file_browser,
            size_hint=(0.95, 0.9),
        )
        self.export_dialog.open()
    
    def _perform_export(self, folder_path):
        """Выполнение экспорта в выбранную папку"""
        if self.export_dialog:
            self.export_dialog.dismiss()
        
        if os.path.isdir(folder_path):
            success = backup_manager.export_backup_file(self.backup_path, folder_path)
            if success:
                toast("Бэкап успешно экспортирован!")
                if self.callback:
                    self.callback()
            else:
                toast("Ошибка экспорта!")
        else:
            toast("Выберите папку, а не файл!")

class ImportDialog(MDBoxLayout):
    def __init__(self, callback, **kwargs):
        super().__init__(**kwargs)
        self.callback = callback
        self.import_dir = Path("backups_import")
        self.import_dir.mkdir(exist_ok=True)
        
    def import_from_app_folder(self):
        """Импорт из специальной папки приложения"""
        self.scan_import_folder()
    
    def import_from_custom_source(self):
        """Импорт с выбором файла через файловый браузер"""
        # Проверяем разрешения для Android
        if not check_android_permissions():
            toast("Необходимы разрешения для доступа к файлам!")
            return
            
        file_browser = FileBrowserDialog(callback=self._perform_import_selection)
        self.import_dialog = MDDialog(
            title="Выберите файл для импорта",
            type="custom",
            content_cls=file_browser,
            size_hint=(0.95, 0.9),
        )
        self.import_dialog.open()
    
    def _perform_import_selection(self, file_path):
        """Обработка выбора файла для импорта"""
        if hasattr(self, 'import_dialog') and self.import_dialog:
            self.import_dialog.dismiss()
        
        if not os.path.exists(file_path):
            toast("Файл не существует!")
            return
        
        # Проверяем размер файла для выбора метода импорта
        file_size = os.path.getsize(file_path)
        if file_size > 1024 * 1024:  # Если файл больше 1MB
            self._show_import_method_dialog(file_path)
        else:
            self._perform_import_confirmation(file_path)
    
    def _show_import_method_dialog(self, file_path):
        """Показать диалог выбора метода импорта для больших файлов"""
        optimized_dialog = OptimizedImportDialog(
            file_path=file_path,
            callback=self.on_import_complete
        )
        self.optimized_dialog = MDDialog(
            title="Выбор метода импорта",
            type="custom",
            content_cls=optimized_dialog,
            size_hint=(0.9, 0.6),
        )
        self.optimized_dialog.open()
    
    def scan_import_folder(self):
        """Сканирование папки импорта на наличие файлов"""
        import_list = self.ids.import_file_list
        import_list.clear_widgets()
        
        try:
            files = list(self.import_dir.glob("*.json"))
            files.extend(list(self.import_dir.glob("*.backup")))
            files.extend(list(self.import_dir.glob("*")))  # Все файлы
            
            if not files:
                item = OneLineListItem(text="Файлы не найдены")
                import_list.add_widget(item)
                self.ids.import_status.text = "Поместите файлы в папку 'backups_import'"
                return
            
            for file_path in files:
                if file_path.is_file():
                    file_size = file_path.stat().st_size
                    size_info = f" ({file_size // 1024} KB)" if file_size > 1024 else ""
                    
                    item = OneLineAvatarIconListItem(
                        text=f"📄 {file_path.name}{size_info}",
                        on_release=lambda x, f=file_path: self._perform_import_selection(str(f))
                    )
                    import_list.add_widget(item)
            
            self.ids.import_status.text = f"Найдено {len(files)} файлов"
            
        except Exception as e:
            toast(f"Ошибка сканирования: {str(e)}")
    
    def _perform_import_confirmation(self, file_path):
        """Подтверждение импорта"""
        confirmation_dialog = MDDialog(
            title="Подтверждение импорта",
            text=f"Импортировать бэкап:\n{os.path.basename(file_path)}?",
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: confirmation_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="Импортировать",
                    on_release=lambda x: self._final_import(file_path, confirmation_dialog)
                ),
            ],
        )
        confirmation_dialog.open()
    
    def _final_import(self, file_path, dialog):
        """Финальный импорт"""
        dialog.dismiss()
        
        success = backup_manager.import_backup_file(file_path)
        if success:
            toast("Бэкап успешно импортирован!")
            if self.callback:
                self.callback()
        else:
            toast("Ошибка импорта бэкапа!")

class BackupScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None
        self.export_dialog = None
        self.import_dialog = None
    
    def is_android(self):
        """Проверка платформы"""
        return platform == 'android'
    
    def android_export_backup(self, backup_path):
        """Альтернативный экспорт для Android"""
        try:
            # Для Android используем стандартный метод с Downloads папкой
            success = backup_manager.export_backup_file(backup_path)
            if success:
                toast("Бэкап экспортирован в папку Загрузки!")
            return success
            
        except Exception as e:
            toast(f"Ошибка экспорта на Android: {str(e)}")
            return False
    
    def on_enter(self):
        """При входе на экран проверяем разрешения и загружаем бэкапы"""
        # Проверяем разрешения для Android
        if self.is_android():
            check_android_permissions()
        
        self.load_backups()
    
    def load_backups(self):
        """Загрузка списка бэкапов"""
        backup_list = self.ids.backup_list
        backup_list.clear_widgets()
        
        backups = backup_manager.get_backup_files()
        
        if not backups:
            item = OneLineListItem(text="Нет доступных бэкапов")
            backup_list.add_widget(item)
            return
        
        for backup in backups:
            item = OneLineAvatarIconListItem(
                text=f"{backup['name']} ({backup['readable_size']})",
                secondary_text=backup['date'].strftime("%d.%m.%Y %H:%M"),
                on_release=lambda x, b=backup: self.show_backup_actions(b)
            )
            backup_list.add_widget(item)
    
    def create_backup(self):
        """Создание нового бэкапа"""
        result = backup_manager.export_database()
        if result:
            self.load_backups()
            toast("Бэкап успешно создан!")
    
    def show_backup_actions(self, backup):
        """Показать диалог действий с бэкапом"""
        self.dialog = MDDialog(
            title=f"Бэкап: {backup['name']}",
            text=f"Размер: {backup['readable_size']}\nДата: {backup['date'].strftime('%d.%m.%Y %H:%M')}",
            buttons=[
                MDFlatButton(
                    text="📤 Экспорт...",
                    on_release=lambda x: self.export_backup(backup['path'])
                ),
                MDFlatButton(
                    text="🔄 Восстановить",
                    on_release=lambda x: self.restore_backup(backup['path'])
                ),
                MDFlatButton(
                    text="🗑️ Удалить", 
                    on_release=lambda x: self.delete_backup(backup['path'])
                ),
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: self.dialog.dismiss()
                ),
            ],
        )
        self.dialog.open()
    
    def export_backup(self, backup_path):
        """Экспорт бэкапа"""
        if self.dialog:
            self.dialog.dismiss()
        
        # Для Android используем упрощенный экспорт
        if self.is_android():
            self.android_export_backup(backup_path)
            return
        
        # Для Windows используем полный диалог экспорта
        self.export_dialog = MDDialog(
            title="Экспорт бэкапа",
            type="custom",
            content_cls=ExportDialog(
                backup_path=backup_path,
                callback=self.on_export_complete
            ),
            size_hint=(0.9, 0.8),
        )
        self.export_dialog.open()
    
    def on_export_complete(self):
        """Завершение экспорта"""
        if self.export_dialog:
            self.export_dialog.dismiss()
        self.load_backups()
    
    def show_import_dialog(self):
        """Показать диалог импорта"""
        self.import_dialog = MDDialog(
            title="Импорт бэкапа",
            type="custom",
            content_cls=ImportDialog(callback=self.on_import_complete),
            size_hint=(0.95, 0.9),
        )
        self.import_dialog.open()
    
    def on_import_complete(self):
        """Завершение импорта"""
        if self.import_dialog:
            self.import_dialog.dismiss()
        self.load_backups()
        toast("Список бэкапов обновлен!")
    
    def restore_backup(self, file_path):
        """Восстановление из бэкапа"""
        if self.dialog:
            self.dialog.dismiss()
        
        confirm_dialog = MDDialog(
            title="Подтверждение восстановления",
            text="ВНИМАНИЕ! Текущие данные будут заменены. Продолжить?",
            buttons=[
                MDFlatButton(
                    text="Восстановить",
                    on_release=lambda x: self._perform_restore(file_path, confirm_dialog)
                ),
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: confirm_dialog.dismiss()
                ),
            ],
        )
        confirm_dialog.open()
    
    def _perform_restore(self, file_path, confirm_dialog):
        """Выполнение восстановления"""
        confirm_dialog.dismiss()
        
        # Проверяем размер файла для выбора метода
        file_size = os.path.getsize(file_path)
        if file_size > 1024 * 1024:  # Если файл больше 1MB
            success = backup_manager.import_database_optimized(file_path)
        else:
            success = backup_manager.import_database(file_path)
            
        if success:
            toast("Данные успешно восстановлены!")
        else:
            toast("Ошибка при восстановлении!")
        
        self.load_backups()
    
    def delete_backup(self, file_path):
        """Удаление бэкапа"""
        if self.dialog:
            self.dialog.dismiss()
        
        if backup_manager.delete_backup(file_path):
            self.load_backups()
    
    def go_back(self):
        """Возврат на главный экран"""
        self.manager.current = 'main'