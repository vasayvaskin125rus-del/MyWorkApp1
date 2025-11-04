from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, BooleanProperty, NumericProperty
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.textfield import MDTextField
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.list import OneLineListItem
from kivymd.uix.selectioncontrol import MDSwitch
from kivymd.toast import toast
from kivymd.app import MDApp
from database import db
from typing import Any

Builder.load_string("""
<SettingCard>:
    orientation: 'vertical'
    size_hint_y: None
    height: content.height + dp(20)
    padding: "10dp"
    spacing: "5dp"
    elevation: 1
    md_bg_color: app.theme_cls.bg_normal
    
    MDBoxLayout:
        id: content
        orientation: 'vertical'
        spacing: "10dp"
        size_hint_y: None
        adaptive_height: True
        
        MDBoxLayout:
            orientation: 'horizontal'
            size_hint_y: None
            height: "40dp"
            
            MDLabel:
                id: title_label
                text: root.title
                font_style: 'Subtitle1'
                theme_text_color: 'Primary'
                size_hint_x: 0.7
                bold: True
            
            MDLabel:
                id: value_label
                text: root.display_value
                font_style: 'Body2'
                theme_text_color: 'Secondary'
                size_hint_x: 0.3
                halign: 'right'
        
        MDLabel:
            id: description_label
            text: root.description
            font_style: 'Caption'
            theme_text_color: 'Hint'
            size_hint_y: None
            height: self.texture_size[1] if root.description else 0
        
        MDBoxLayout:
            id: control_container
            size_hint_y: None
            height: "50dp" if len(control_container.children) > 0 else 0

<SettingsScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "Настройки приложения"
            elevation: 10
            left_action_items: [['arrow-left', lambda x: root.go_back()]]
            right_action_items: [['cog', lambda x: root.show_advanced_settings()]]
        
        ScrollView:
            do_scroll_x: False
            
            MDBoxLayout:
                id: settings_container
                orientation: 'vertical'
                padding: "15dp"
                spacing: "10dp"
                adaptive_height: True
                size_hint_y: None

<ThemeSettingsDialog>:
    orientation: 'vertical'
    spacing: "15dp"
    padding: "10dp"
    size_hint_y: None
    height: "350dp"
    
    MDLabel:
        text: "Настройки внешнего вида"
        font_style: 'H6'
        halign: 'center'
        size_hint_y: None
        height: "40dp"
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Стиль темы:"
            size_hint_x: 0.4
            bold: True
        
        MDTextField:
            id: theme_style_input
            hint_text: "Светлая/Темная"
            text: root.current_theme_style
            size_hint_x: 0.6
            on_focus: if self.focus: root.show_theme_menu()
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Основной цвет:"
            size_hint_x: 0.4
            bold: True
        
        MDTextField:
            id: primary_color_input
            hint_text: "Основной цвет"
            text: root.current_primary_color
            size_hint_x: 0.6
            on_focus: if self.focus: root.show_primary_colors_menu()
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Акцентный цвет:"
            size_hint_x: 0.4
            bold: True
        
        MDTextField:
            id: accent_color_input
            hint_text: "Акцентный цвет"
            text: root.current_accent_color
            size_hint_x: 0.6
            on_focus: if self.focus: root.show_accent_colors_menu()
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Размер шрифта:"
            size_hint_x: 0.4
            bold: True
        
        MDTextField:
            id: font_size_input
            hint_text: "Размер шрифта"
            text: root.current_font_size
            size_hint_x: 0.6
            on_focus: if self.focus: root.show_font_size_menu()
    
    MDBoxLayout:
        size_hint_y: None
        height: "50dp"
        spacing: "10dp"
        
        MDFlatButton:
            text: "Сбросить"
            on_release: root.reset_to_default()
            size_hint_x: 0.33
        
        MDFlatButton:
            text: "Отмена"
            on_release: root.cancel_changes()
            size_hint_x: 0.33
        
        MDRaisedButton:
            text: "Применить"
            on_release: root.apply_changes()
            size_hint_x: 0.34

<SalarySettingsDialog>:
    orientation: 'vertical'
    spacing: "15dp"
    padding: "10dp"
    size_hint_y: None
    height: "400dp"
    
    MDLabel:
        text: "Настройки расчета зарплаты"
        font_style: 'H6'
        halign: 'center'
        size_hint_y: None
        height: "40dp"
    
    MDTextField:
        id: salary_base_input
        hint_text: "Базовый оклад за период"
        text: str(root.salary_base)
        input_filter: 'float'
        helper_text: "Окладная часть за период"
        helper_text_mode: "on_focus"
    
    MDTextField:
        id: salary_threshold_input
        hint_text: "Порог для премиальной части"
        text: str(root.salary_threshold)
        input_filter: 'float'
        helper_text: "Сумма после которой включается множитель"
        helper_text_mode: "on_focus"
    
    MDTextField:
        id: salary_multiplier_input
        hint_text: "Множитель превышения"
        text: str(root.salary_multiplier)
        input_filter: 'float'
        helper_text: "Во сколько раз умножается превышение порога"
        helper_text_mode: "on_focus"
    
    MDTextField:
        id: daily_rate_input
        hint_text: "Ставка за день"
        text: str(root.daily_rate)
        input_filter: 'float'
        helper_text: "Обязательная минимальная ставка за рабочий день"
        helper_text_mode: "on_focus"
    
    MDBoxLayout:
        size_hint_y: None
        height: "50dp"
        spacing: "10dp"
        
        MDFlatButton:
            text: "Сбросить"
            on_release: root.reset_to_default()
            size_hint_x: 0.33
        
        MDFlatButton:
            text: "Отмена"
            on_release: root.cancel_changes()
            size_hint_x: 0.33
        
        MDRaisedButton:
            text: "Сохранить"
            on_release: root.save_changes()
            size_hint_x: 0.34

<BasicSettingsDialog>:
    orientation: 'vertical'
    spacing: "15dp"
    padding: "10dp"
    size_hint_y: None
    height: "250dp"
    
    MDLabel:
        text: "Основные настройки"
        font_style: 'H6'
        halign: 'center'
        size_hint_y: None
        height: "40dp"
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Единица измерения:"
            size_hint_x: 0.4
            bold: True
        
        MDTextField:
            id: default_unit_input
            hint_text: "Единица по умолчанию"
            text: root.default_unit
            size_hint_x: 0.6
            on_focus: if self.focus: root.show_units_menu()
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Формат даты:"
            size_hint_x: 0.4
            bold: True
        
        MDTextField:
            id: date_format_input
            hint_text: "Формат даты"
            text: root.date_format
            size_hint_x: 0.6
            on_focus: if self.focus: root.show_date_formats_menu()
    
    MDBoxLayout:
        size_hint_y: None
        height: "50dp"
        spacing: "10dp"
        
        MDFlatButton:
            text: "Сбросить"
            on_release: root.reset_to_default()
            size_hint_x: 0.33
        
        MDFlatButton:
            text: "Отмена"
            on_release: root.cancel_changes()
            size_hint_x: 0.33
        
        MDRaisedButton:
            text: "Сохранить"
            on_release: root.save_changes()
            size_hint_x: 0.34

<NotificationsSettingsDialog>:
    orientation: 'vertical'
    spacing: "15dp"
    padding: "10dp"
    size_hint_y: None
    height: "350dp"
    
    MDLabel:
        text: "Настройки уведомлений"
        font_style: 'H6'
        halign: 'center'
        size_hint_y: None
        height: "40dp"
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Авто-бэкап:"
            size_hint_x: 0.6
            bold: True
        
        MDSwitch:
            id: auto_backup_switch
            active: root.auto_backup
            pos_hint: {'center_y': 0.5}
            size_hint_x: 0.4
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Интервал бэкапов:"
            size_hint_x: 0.6
            bold: True
        
        MDTextField:
            id: backup_interval_input
            hint_text: "Дни"
            text: str(root.backup_interval)
            input_filter: 'int'
            size_hint_x: 0.4
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Уведомлять о конце периода:"
            size_hint_x: 0.6
            bold: True
        
        MDSwitch:
            id: notify_period_end_switch
            active: root.notify_period_end
            pos_hint: {'center_y': 0.5}
            size_hint_x: 0.4
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDLabel:
            text: "Уведомлять о низких остатках:"
            size_hint_x: 0.6
            bold: True
        
        MDSwitch:
            id: notify_low_stock_switch
            active: root.notify_low_stock
            pos_hint: {'center_y': 0.5}
            size_hint_x: 0.4
    
    MDBoxLayout:
        size_hint_y: None
        height: "50dp"
        spacing: "10dp"
        
        MDFlatButton:
            text: "Сбросить"
            on_release: root.reset_to_default()
            size_hint_x: 0.33
        
        MDFlatButton:
            text: "Отмена"
            on_release: root.cancel_changes()
            size_hint_x: 0.33
        
        MDRaisedButton:
            text: "Сохранить"
            on_release: root.save_changes()
            size_hint_x: 0.34
""")

class SettingCard(MDCard):
    title = StringProperty("")
    description = StringProperty("")
    display_value = StringProperty("")
    setting_key = StringProperty("")
    setting_type = StringProperty("string")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.setup_control()
    
    def setup_control(self):
        """Настройка элемента управления в зависимости от типа настройки"""
        control_container = self.ids.control_container
        control_container.clear_widgets()
        
        if self.setting_type == 'bool':
            self.setup_switch()
        else:
            # Для всех остальных типов - кнопка "Изменить"
            self.setup_button("Изменить", self.on_edit_click)
    
    def setup_switch(self):
        """Настройка переключателя для булевых значений"""
        switch = MDSwitch(
            pos_hint={'center_y': 0.5},
            active=bool(self.display_value == 'Вкл' or self.display_value == 'True'),
            on_active=self.on_switch_change
        )
        self.ids.control_container.add_widget(switch)
    
    def setup_button(self, button_text, callback):
        """Настройка кнопки для сложных настроек"""
        button = MDFlatButton(
            text=button_text,
            size_hint=(None, None),
            size=("100dp", "40dp"),
            on_release=callback
        )
        self.ids.control_container.add_widget(button)
    
    def on_switch_change(self, instance, value):
        """Обработка изменения переключателя"""
        new_value = "1" if value else "0"
        self.update_setting(new_value)
        self.display_value = "Вкл" if value else "Выкл"
    
    def on_edit_click(self, instance):
        """Обработка клика по кнопке редактирования"""
        app = MDApp.get_running_app()
        
        # Определяем, какой диалог открыть по ключу настройки
        if self.setting_key in ['theme_style', 'primary_color', 'accent_color', 'font_size']:
            # Открываем диалог настроек темы
            content = ThemeSettingsDialog()
            dialog = MDDialog(
                title="Настройки внешнего вида",
                type="custom",
                content_cls=content,
            )
            content.dialog = dialog
            dialog.open()
            
        elif self.setting_key.startswith('salary_') or self.setting_key == 'daily_rate':
            # Открываем диалог настроек зарплаты
            content = SalarySettingsDialog()
            dialog = MDDialog(
                title="Настройки расчета зарплаты",
                type="custom",
                content_cls=content,
            )
            content.dialog = dialog
            dialog.open()
            
        elif self.setting_key in ['default_unit', 'date_format']:
            # Открываем диалог основных настроек
            content = BasicSettingsDialog()
            dialog = MDDialog(
                title="Основные настройки",
                type="custom",
                content_cls=content,
            )
            content.dialog = dialog
            dialog.open()
            
        elif self.setting_key in ['auto_backup', 'backup_interval', 'notify_period_end', 'notify_low_stock']:
            # Открываем диалог настроек уведомлений
            content = NotificationsSettingsDialog()
            dialog = MDDialog(
                title="Настройки уведомлений",
                type="custom",
                content_cls=content,
            )
            content.dialog = dialog
            dialog.open()
    
    def update_setting(self, new_value):
        """Обновление настройки в базе данных"""
        app = MDApp.get_running_app()
        success = app.update_setting(self.setting_key, new_value)
        if success:
            toast("Настройка обновлена")
            # Обновляем отображаемое значение
            self.display_value = self.format_display_value(new_value, self.setting_type)
        else:
            toast("Ошибка обновления настройки")
    
    def format_display_value(self, value, setting_type):
        """Форматирование значения для отображения"""
        if setting_type == 'bool':
            return "Вкл" if value else "Выкл"
        elif setting_type == 'float':
            try:
                return f"{float(value):.2f}"
            except (ValueError, TypeError):
                return str(value)
        elif setting_type == 'int':
            try:
                return str(int(value))
            except (ValueError, TypeError):
                return str(value)
        else:
            # Для групповых настроек показываем "Настроить"
            if setting_type == 'string' and value:
                return "Настроить"
            return "Настроить"


class ThemeSettingsDialog(BoxLayout):
    current_theme_style = StringProperty("Light")
    current_primary_color = StringProperty("Blue")
    current_accent_color = StringProperty("Amber")
    current_font_size = StringProperty("medium")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.load_current_settings()
    
    def load_current_settings(self):
        """Загрузка текущих настроек темы"""
        app = MDApp.get_running_app()
        self.current_theme_style = app.settings.get('theme_style', 'Light')
        self.current_primary_color = app.settings.get('primary_color', 'Blue')
        self.current_accent_color = app.settings.get('accent_color', 'Amber')
        self.current_font_size = app.settings.get('font_size', 'medium')
    
    def show_theme_menu(self):
        """Показать меню выбора стиля темы"""
        theme_styles = ['Light', 'Dark']
        
        menu_items = []
        for style in theme_styles:
            item = {
                "text": style,
                "viewclass": "OneLineListItem",
                "height": 44,
                "on_release": lambda x=style: self.select_theme_style(x),
            }
            menu_items.append(item)
        
        menu = MDDropdownMenu(
            caller=self.ids.theme_style_input,
            items=menu_items,
            position="bottom",
            width_mult=4,
        )
        menu.open()
    
    def show_primary_colors_menu(self):
        """Показать меню выбора основного цвета"""
        colors = ['Red', 'Pink', 'Purple', 'DeepPurple', 'Indigo', 'Blue', 
                 'LightBlue', 'Cyan', 'Teal', 'Green', 'LightGreen', 'Lime', 
                 'Yellow', 'Amber', 'Orange', 'DeepOrange', 'Brown', 'Gray', 'BlueGray']
        
        menu_items = []
        for color in colors:
            item = {
                "text": color,
                "viewclass": "OneLineListItem",
                "height": 44,
                "on_release": lambda x=color: self.select_primary_color(x),
            }
            menu_items.append(item)
        
        menu = MDDropdownMenu(
            caller=self.ids.primary_color_input,
            items=menu_items,
            position="bottom",
            width_mult=4,
        )
        menu.open()
    
    def show_accent_colors_menu(self):
        """Показать меню выбора акцентного цвета"""
        colors = ['Red', 'Pink', 'Purple', 'DeepPurple', 'Indigo', 'Blue', 
                 'LightBlue', 'Cyan', 'Teal', 'Green', 'LightGreen', 'Lime', 
                 'Yellow', 'Amber', 'Orange', 'DeepOrange']
        
        menu_items = []
        for color in colors:
            item = {
                "text": color,
                "viewclass": "OneLineListItem",
                "height": 44,
                "on_release": lambda x=color: self.select_accent_color(x),
            }
            menu_items.append(item)
        
        menu = MDDropdownMenu(
            caller=self.ids.accent_color_input,
            items=menu_items,
            position="bottom",
            width_mult=4,
        )
        menu.open()
    
    def show_font_size_menu(self):
        """Показать меню выбора размера шрифта"""
        font_sizes = ['small', 'medium', 'large']
        
        menu_items = []
        for size in font_sizes:
            item = {
                "text": size,
                "viewclass": "OneLineListItem",
                "height": 44,
                "on_release": lambda x=size: self.select_font_size(x),
            }
            menu_items.append(item)
        
        menu = MDDropdownMenu(
            caller=self.ids.font_size_input,
            items=menu_items,
            position="bottom",
            width_mult=4,
        )
        menu.open()
    
    def select_theme_style(self, style):
        """Выбор стиля темы"""
        self.current_theme_style = style
        self.ids.theme_style_input.text = style
    
    def select_primary_color(self, color):
        """Выбор основного цвета"""
        self.current_primary_color = color
        self.ids.primary_color_input.text = color
    
    def select_accent_color(self, color):
        """Выбор акцентного цвета"""
        self.current_accent_color = color
        self.ids.accent_color_input.text = color
    
    def select_font_size(self, size):
        """Выбор размера шрифта"""
        self.current_font_size = size
        self.ids.font_size_input.text = size
    
    def apply_changes(self):
        """Применение изменений темы"""
        app = MDApp.get_running_app()
        
        # Обновляем настройки
        app.update_setting('theme_style', self.current_theme_style)
        app.update_setting('primary_color', self.current_primary_color)
        app.update_setting('accent_color', self.current_accent_color)
        app.update_setting('font_size', self.current_font_size)
        
        # Применяем настройки
        app.apply_settings()
        
        toast("Настройки внешнего вида применены")
        if hasattr(self, 'dialog'):
            self.dialog.dismiss()
    
    def reset_to_default(self):
        """Сброс настроек к значениям по умолчанию"""
        self.current_theme_style = "Light"
        self.current_primary_color = "Blue"
        self.current_accent_color = "Amber"
        self.current_font_size = "medium"
        
        # Обновляем поля ввода
        self.ids.theme_style_input.text = "Light"
        self.ids.primary_color_input.text = "Blue"
        self.ids.accent_color_input.text = "Amber"
        self.ids.font_size_input.text = "medium"
        
        toast("Настройки сброшены к значениям по умолчанию")
    
    def cancel_changes(self):
        """Отмена изменений"""
        if hasattr(self, 'dialog'):
            self.dialog.dismiss()


class SalarySettingsDialog(BoxLayout):
    salary_base = NumericProperty(40000)
    salary_threshold = NumericProperty(40000)
    salary_multiplier = NumericProperty(2)
    daily_rate = NumericProperty(1818)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.load_current_settings()
    
    def load_current_settings(self):
        """Загрузка текущих настроек зарплаты"""
        app = MDApp.get_running_app()
        self.salary_base = app.settings.get('salary_base', 40000)
        self.salary_threshold = app.settings.get('salary_threshold', 40000)
        self.salary_multiplier = app.settings.get('salary_multiplier', 2)
        self.daily_rate = app.settings.get('daily_rate', 1818)
    
    def save_changes(self):
        """Сохранение изменений настроек зарплаты"""
        try:
            app = MDApp.get_running_app()
            
            # Получаем значения из полей ввода
            salary_base = float(self.ids.salary_base_input.text)
            salary_threshold = float(self.ids.salary_threshold_input.text)
            salary_multiplier = float(self.ids.salary_multiplier_input.text)
            daily_rate = float(self.ids.daily_rate_input.text)
            
            # Проверяем корректность значений
            if salary_base < 0 or salary_threshold < 0 or salary_multiplier < 1 or daily_rate < 0:
                toast("Некорректные значения! Проверьте введенные данные.")
                return
            
            # Сохраняем настройки
            app.update_setting('salary_base', salary_base)
            app.update_setting('salary_threshold', salary_threshold)
            app.update_setting('salary_multiplier', salary_multiplier)
            app.update_setting('daily_rate', daily_rate)
            
            toast("Настройки зарплаты сохранены")
            if hasattr(self, 'dialog'):
                self.dialog.dismiss()
                
        except ValueError:
            toast("Ошибка: введите корректные числовые значения")
    
    def reset_to_default(self):
        """Сброс настроек к значениям по умолчанию"""
        self.salary_base = 40000
        self.salary_threshold = 40000
        self.salary_multiplier = 2
        self.daily_rate = 1818
        
        # Обновляем поля ввода
        self.ids.salary_base_input.text = "40000"
        self.ids.salary_threshold_input.text = "40000"
        self.ids.salary_multiplier_input.text = "2"
        self.ids.daily_rate_input.text = "1818"
        
        toast("Настройки сброшены к значениям по умолчанию")
    
    def cancel_changes(self):
        """Отмена изменений"""
        if hasattr(self, 'dialog'):
            self.dialog.dismiss()


class BasicSettingsDialog(BoxLayout):
    default_unit = StringProperty("шт")
    date_format = StringProperty("dd.mm.yyyy")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.load_current_settings()
    
    def load_current_settings(self):
        """Загрузка текущих основных настроек"""
        app = MDApp.get_running_app()
        self.default_unit = app.settings.get('default_unit', 'шт')
        self.date_format = app.settings.get('date_format', 'dd.mm.yyyy')
    
    def show_units_menu(self):
        """Показать меню выбора единиц измерения"""
        units = ['шт', 'м', 'м.кв', 'кг', 'л', 'упак']
        
        menu_items = []
        for unit in units:
            item = {
                "text": unit,
                "viewclass": "OneLineListItem",
                "height": 44,
                "on_release": lambda x=unit: self.select_unit(x),
            }
            menu_items.append(item)
        
        menu = MDDropdownMenu(
            caller=self.ids.default_unit_input,
            items=menu_items,
            position="bottom",
            width_mult=4,
        )
        menu.open()
    
    def show_date_formats_menu(self):
        """Показать меню выбора формата даты"""
        formats = ['dd.mm.yyyy', 'dd/mm/yyyy', 'yyyy-mm-dd', 'mm/dd/yyyy']
        
        menu_items = []
        for fmt in formats:
            item = {
                "text": fmt,
                "viewclass": "OneLineListItem",
                "height": 44,
                "on_release": lambda x=fmt: self.select_date_format(x),
            }
            menu_items.append(item)
        
        menu = MDDropdownMenu(
            caller=self.ids.date_format_input,
            items=menu_items,
            position="bottom",
            width_mult=4,
        )
        menu.open()
    
    def select_unit(self, unit):
        """Выбор единицы измерения"""
        self.default_unit = unit
        self.ids.default_unit_input.text = unit
    
    def select_date_format(self, date_format):
        """Выбор формата даты"""
        self.date_format = date_format
        self.ids.date_format_input.text = date_format
    
    def save_changes(self):
        """Сохранение изменений основных настроек"""
        app = MDApp.get_running_app()
        
        # Сохраняем настройки
        app.update_setting('default_unit', self.default_unit)
        app.update_setting('date_format', self.date_format)
        
        toast("Основные настройки сохранены")
        if hasattr(self, 'dialog'):
            self.dialog.dismiss()
    
    def reset_to_default(self):
        """Сброс настроек к значениям по умолчанию"""
        self.default_unit = "шт"
        self.date_format = "dd.mm.yyyy"
        
        # Обновляем поля ввода
        self.ids.default_unit_input.text = "шт"
        self.ids.date_format_input.text = "dd.mm.yyyy"
        
        toast("Настройки сброшены к значениям по умолчанию")
    
    def cancel_changes(self):
        """Отмена изменений"""
        if hasattr(self, 'dialog'):
            self.dialog.dismiss()


class NotificationsSettingsDialog(BoxLayout):
    auto_backup = BooleanProperty(True)
    backup_interval = NumericProperty(7)
    notify_period_end = BooleanProperty(True)
    notify_low_stock = BooleanProperty(True)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.load_current_settings()
    
    def load_current_settings(self):
        """Загрузка текущих настроек уведомлений"""
        app = MDApp.get_running_app()
        self.auto_backup = app.settings.get('auto_backup', True)
        self.backup_interval = app.settings.get('backup_interval', 7)
        self.notify_period_end = app.settings.get('notify_period_end', True)
        self.notify_low_stock = app.settings.get('notify_low_stock', True)
    
    def save_changes(self):
        """Сохранение изменений настроек уведомлений"""
        try:
            app = MDApp.get_running_app()
            
            # Получаем значения из полей ввода
            backup_interval = int(self.ids.backup_interval_input.text)
            
            # Проверяем корректность значений
            if backup_interval < 1:
                toast("Интервал бэкапов должен быть не менее 1 дня")
                return
            
            # Сохраняем настройки
            app.update_setting('auto_backup', self.ids.auto_backup_switch.active)
            app.update_setting('backup_interval', backup_interval)
            app.update_setting('notify_period_end', self.ids.notify_period_end_switch.active)
            app.update_setting('notify_low_stock', self.ids.notify_low_stock_switch.active)
            
            toast("Настройки уведомлений сохранены")
            if hasattr(self, 'dialog'):
                self.dialog.dismiss()
                
        except ValueError:
            toast("Ошибка: введите корректное число для интервала бэкапов")
    
    def reset_to_default(self):
        """Сброс настроек к значениям по умолчанию"""
        self.auto_backup = True
        self.backup_interval = 7
        self.notify_period_end = True
        self.notify_low_stock = True
        
        # Обновляем поля ввода
        self.ids.auto_backup_switch.active = True
        self.ids.backup_interval_input.text = "7"
        self.ids.notify_period_end_switch.active = True
        self.ids.notify_low_stock_switch.active = True
        
        toast("Настройки сброшены к значениям по умолчанию")
    
    def cancel_changes(self):
        """Отмена изменений"""
        if hasattr(self, 'dialog'):
            self.dialog.dismiss()


class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def on_enter(self, *args):
        """Вызывается при входе на экран"""
        self.load_settings()
    
    def load_settings(self):
        """Загрузка и отображение настроек"""
        try:
            container = self.ids.settings_container
            container.clear_widgets()
            
            # Группируем настройки по категориям - ТЕПЕРЬ ОДНА КАРТОЧКА НА КАТЕГОРИЮ
            settings_groups = {
                "🎨 Внешний вид": [
                    ('theme_style', 'Стиль темы', 'string'),
                ],
                "💰 Расчет зарплаты": [
                    ('salary_base', 'Расчет зарплаты', 'string'),
                ],
                "⚙️ Основные настройки": [
                    ('default_unit', 'Основные настройки', 'string'),
                ],
                "🔔 Уведомления": [
                    ('auto_backup', 'Уведомления', 'string'),
                ]
            }
            
            app = MDApp.get_running_app()
            
            for category, settings in settings_groups.items():
                # Добавляем заголовок категории
                category_label = MDLabel(
                    text=category,
                    font_style='H5',
                    theme_text_color='Primary',
                    size_hint_y=None,
                    height="40dp",
                    bold=True
                )
                container.add_widget(category_label)
                
                # Добавляем настройки категории
                for setting_key, title, setting_type in settings:
                    setting_value = app.settings.get(setting_key, '')
                    
                    # Форматируем значение для отображения
                    display_value = self.format_display_value(setting_value, setting_type)
                    
                    # Получаем описание
                    description = self.get_setting_description(setting_key)
                    
                    # Создаем карточку настройки
                    card = SettingCard(
                        title=title,
                        description=description,
                        display_value=display_value,
                        setting_key=setting_key,
                        setting_type=setting_type
                    )
                    container.add_widget(card)
                
                # Добавляем разделитель между категориями
                separator = MDLabel(
                    text="",
                    size_hint_y=None,
                    height="20dp"
                )
                container.add_widget(separator)
            
        except Exception as e:
            print(f"Ошибка загрузки настроек: {e}")
            toast("Ошибка загрузки настроек")
    
    def format_display_value(self, value, setting_type):
        """Форматирование значения для отображения"""
        if setting_type == 'bool':
            return "Вкл" if value else "Выкл"
        elif setting_type == 'float':
            try:
                return f"{float(value):.2f}"
            except (ValueError, TypeError):
                return str(value)
        elif setting_type == 'int':
            try:
                return str(int(value))
            except (ValueError, TypeError):
                return str(value)
        else:
            # Для групповых настроек показываем "Настроить"
            if setting_type == 'string' and value:
                return "Настроить"
            return "Настроить"
    
    def get_setting_description(self, setting_key):
        """Получение описания для настройки"""
        descriptions = {
            'theme_style': 'Светлая или темная тема интерфейса (включает настройки цвета и шрифта)',
            'salary_base': 'Настройки расчета заработной платы (оклад, пороги, множители)',
            'default_unit': 'Основные настройки приложения (единицы измерения, форматы дат)',
            'auto_backup': 'Настройки уведомлений и автоматических действий (бэкапы, напоминания)',
        }
        return descriptions.get(setting_key, '')
    
    def show_advanced_settings(self):
        """Показать расширенные настройки"""
        def reset_all_settings(instance):
            try:
                success = db.reset_settings()
                if success:
                    toast("Все настройки сброшены к значениям по умолчанию")
                    # Перезагружаем настройки в приложении
                    app = MDApp.get_running_app()
                    app.load_settings()
                    app.apply_settings()
                    # Перезагружаем экран настроек
                    self.load_settings()
                else:
                    toast("Ошибка сброса настроек")
                dialog.dismiss()
            except Exception as e:
                toast(f"Ошибка: {str(e)}")
                dialog.dismiss()
        
        dialog = MDDialog(
            title="Расширенные настройки",
            text="Опасные действия. Будьте осторожны!",
            buttons=[
                MDFlatButton(
                    text="Сбросить все настройки",
                    theme_text_color="Error",
                    on_release=reset_all_settings
                ),
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: dialog.dismiss()
                ),
            ],
        )
        dialog.open()
    
    def go_back(self):
        """Возврат на главный экран"""
        self.manager.current = 'main'