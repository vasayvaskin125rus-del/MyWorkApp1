from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivymd.uix.card import MDCard
from kivymd.uix.button import MDRaisedButton
from kivy.uix.boxlayout import BoxLayout

Builder.load_string("""
<MainScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        padding: "20dp"
        spacing: "20dp"
        
        MDLabel:
            text: "Мое рабочее приложение"
            halign: 'center'
            font_style: 'H4'
            size_hint_y: None
            height: self.texture_size[1]
        
        GridLayout:
            cols: 2
            spacing: "15dp"
            padding: "10dp"
            size_hint_y: 0.8
            
            MenuButton:
                text: "Текущий период"
                on_release: root.manager.current = 'current_period'
                
            MenuButton:
                text: "Закрытые периоды"
                on_release: root.manager.current = 'closed_periods'
                
            MenuButton:
                text: "Виды работ"
                on_release: root.manager.current = 'work_types'
                
            MenuButton:
                text: "Мой склад"
                on_release: root.manager.current = 'inventory'
            
            MenuButton:
                text: "Учет расходов"
                on_release: root.manager.current = 'expenses'
                md_bg_color: 0.2, 0.6, 0.8, 1
            
            MenuButton:
                text: "Резервные копии"
                on_release: root.show_backup_view()
                md_bg_color: 0.8, 0.4, 0.2, 1
            
            MenuButton:
                text: "Настройки"
                icon: "cog"
                on_release: root.show_settings()
                md_bg_color: 0.3, 0.5, 0.7, 1

<MenuButton@MDRaisedButton>:
    size_hint: None, None
    size: "150dp", "100dp"
    md_bg_color: app.theme_cls.primary_color
""")

class MainScreen(Screen):
    def show_backup_view(self):
        """Показывает экран управления бэкапами"""
        if hasattr(self, 'manager') and self.manager:
            # Создаем экран бэкапов если его нет
            if not hasattr(self.manager, 'backup_screen'):
                from ui.backup_view import BackupScreen
                self.manager.backup_screen = BackupScreen(name='backup')
                self.manager.add_widget(self.manager.backup_screen)
            
            self.manager.current = 'backup'
    
    def show_settings(self):
        """Показывает экран настроек"""
        if hasattr(self, 'manager') and self.manager:
            # Создаем экран настроек если его нет
            if not hasattr(self.manager, 'settings_screen'):
                from ui.settings_view import SettingsScreen
                self.manager.settings_screen = SettingsScreen(name='settings')
                self.manager.add_widget(self.manager.settings_screen)
            
            self.manager.current = 'settings'