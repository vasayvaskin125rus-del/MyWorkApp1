from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.properties import StringProperty, ListProperty
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.textfield import MDTextField
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.pickers import MDDatePicker  # ИСПРАВЛЕННЫЙ ИМПОРТ
from datetime import datetime, timedelta
from database import db

Builder.load_string("""
<DayCard>:
    date_text: ""
    orientation: 'vertical'
    size_hint: None, None
    size: "100dp", "100dp"
    padding: "5dp"
    spacing: "2dp"
    radius: "8dp"
    elevation: 2
    
    MDLabel:
        text: root.date_text
        font_style: 'H6'
        halign: 'center'
        size_hint_y: None
        height: "25dp"
        theme_text_color: 'Primary'
        bold: True
    
    MDLabel:
        id: amount_label
        text: ""
        font_style: 'Caption'
        halign: 'center'
        size_hint_y: None
        height: "45dp"
        theme_text_color: 'Secondary'
        font_size: '10sp'

<CurrentPeriodScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "Текущий период"
            elevation: 10
            left_action_items: [['arrow-left', lambda x: root.go_back()]]
            right_action_items: [['calendar-arrow-right', lambda x: root.close_period_confirmation()], ['calendar-plus', lambda x: root.show_create_period_dialog()]]
        
        MDBoxLayout:
            orientation: 'horizontal'
            size_hint_y: None
            height: "60dp"
            padding: "10dp"
            spacing: "10dp"
            
            MDLabel:
                id: period_info
                text: "Нет активного периода"
                halign: 'center'
                theme_text_color: 'Primary'
                bold: True
            
            MDRaisedButton:
                text: "Создать период"
                on_release: root.show_create_period_dialog()
                size_hint_x: 0.3
        
        ScrollView:
            MDBoxLayout:
                id: calendar_container
                orientation: 'vertical'
                padding: "10dp"
                spacing: "10dp"
                adaptive_height: True

<CreatePeriodDialogContent>:
    orientation: 'vertical'
    spacing: "15dp"
    size_hint_y: None
    height: "300dp"
    padding: "20dp"
    
    MDLabel:
        text: "Создать новый период"
        font_style: 'H5'
        halign: 'center'
        size_hint_y: None
        height: "40dp"
    
    MDBoxLayout:
        orientation: 'horizontal'
        size_hint_y: None
        height: "60dp"
        spacing: "10dp"
        
        MDTextField:
            id: start_date_field
            hint_text: "Начальная дата (дд.мм.гггг)"
            size_hint_x: 0.7
        
        MDRaisedButton:
            text: "Выбрать"
            size_hint_x: 0.3
            on_release: root.show_start_date_picker()
    
    MDBoxLayout:
        orientation: 'horizontal'
        size_hint_y: None
        height: "60dp"
        spacing: "10dp"
        
        MDTextField:
            id: end_date_field
            hint_text: "Конечная дата (дд.мм.гггг)"
            size_hint_x: 0.7
        
        MDRaisedButton:
            text: "Выбрать"
            size_hint_x: 0.3
            on_release: root.show_end_date_picker()
    
    MDTextField:
        id: period_name_field
        hint_text: "Название периода (необязательно)"
        size_hint_y: None
        height: "60dp"
    
    MDBoxLayout:
        orientation: 'horizontal'
        size_hint_y: None
        height: "50dp"
        spacing: "10dp"
        
        MDFlatButton:
            text: "ОТМЕНА"
            on_release: root.cancel_dialog()
            
        MDRaisedButton:
            text: "СОЗДАТЬ"
            on_release: root.create_period()

<DayInputDialogContent>:
    orientation: 'vertical'
    spacing: "15dp"
    size_hint_y: None
    height: "500dp"
    
    MDLabel:
        text: "Работы за день"
        font_style: 'H6'
        halign: 'center'
        size_hint_y: None
        height: self.texture_size[1]
    
    MDBoxLayout:
        size_hint_y: None
        height: "40dp"
        spacing: "10dp"
        
        MDTextField:
            id: object_field
            hint_text: "Выберите объект"
            size_hint_x: 0.7
            on_focus: if self.focus: root.show_objects_menu()
        
        MDRaisedButton:
            id: new_object_button
            text: "Новый"
            size_hint_x: 0.3
            on_release: root.show_new_object_dialog()
    
    MDBoxLayout:
        size_hint_y: None
        height: "40dp"
        spacing: "10dp"
        
        MDTextField:
            id: work_type_field
            hint_text: "Выберите работу"
            size_hint_x: 0.6
            on_focus: if self.focus: root.show_work_types_menu()
        
        MDTextField:
            id: quantity_field
            hint_text: "Кол-во"
            size_hint_x: 0.4
    
    MDRaisedButton:
        id: add_work_button
        text: "Добавить работу"
        size_hint_y: None
        height: "40dp"
        on_release: root.add_work_entry()
    
    MDLabel:
        text: "Текущие объекты за день:"
        font_style: 'Subtitle1'
        size_hint_y: None
        height: "30dp"
    
    ScrollView:
        MDBoxLayout:
            id: objects_list
            orientation: 'vertical'
            spacing: "5dp"
            adaptive_height: True
    
    ScrollView:
        MDBoxLayout:
            id: works_list
            orientation: 'vertical'
            spacing: "5dp"
            adaptive_height: True

<ObjectCard>:
    object_name: ""
    orientation: 'horizontal'
    size_hint_y: None
    height: "40dp"
    padding: "10dp"
    spacing: "10dp"
    
    MDLabel:
        text: root.object_name
        size_hint_x: 0.7
        theme_text_color: 'Primary'
    
    MDRaisedButton:
        text: "Выбрать"
        size_hint_x: 0.3
        on_release: root.select_object()
""")

class CreatePeriodDialogContent(BoxLayout):
    def __init__(self, parent_screen, **kwargs):
        super().__init__(**kwargs)
        self.parent_screen = parent_screen
    
    def show_start_date_picker(self):
        date_picker = MDDatePicker()
        date_picker.bind(on_save=self.on_start_date_selected)
        date_picker.open()
    
    def show_end_date_picker(self):
        date_picker = MDDatePicker()
        date_picker.bind(on_save=self.on_end_date_selected)
        date_picker.open()
    
    def on_start_date_selected(self, instance, value, date_range=None):
        # Обработка для разных версий KivyMD
        if date_range is None:
            # Новая версия KivyMD
            self.ids.start_date_field.text = value.strftime("%d.%m.%Y")
        else:
            # Старая версия KivyMD
            self.ids.start_date_field.text = value.strftime("%d.%m.%Y")
    
    def on_end_date_selected(self, instance, value, date_range=None):
        # Обработка для разных версий KivyMD
        if date_range is None:
            # Новая версия KivyMD
            self.ids.end_date_field.text = value.strftime("%d.%m.%Y")
        else:
            # Старая версия KivyMD
            self.ids.end_date_field.text = value.strftime("%d.%m.%Y")
    
    def cancel_dialog(self):
        if hasattr(self, 'dialog'):
            self.dialog.dismiss()
    
    def create_period(self):
        start_date_text = self.ids.start_date_field.text.strip()
        end_date_text = self.ids.end_date_field.text.strip()
        period_name = self.ids.period_name_field.text.strip()
        
        # Валидация дат
        try:
            start_date = datetime.strptime(start_date_text, "%d.%m.%Y")
            end_date = datetime.strptime(end_date_text, "%d.%m.%Y")
            
            if start_date >= end_date:
                self.show_error("Начальная дата должна быть раньше конечной")
                return
                
        except ValueError:
            self.show_error("Введите даты в формате дд.мм.гггг")
            return
        
        # Проверка пересечения периодов
        if db.check_period_overlap(start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")):
            self.show_error("Период пересекается с существующим периодом")
            return
        
        # Создание периода
        period_id = db.create_flexible_period(
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d"),
            period_name if period_name else None
        )
        
        if period_id:
            if hasattr(self, 'dialog'):
                self.dialog.dismiss()
            
            self.parent_screen.check_current_period()
            self.parent_screen.show_success("Период успешно создан!")
        else:
            self.show_error("Ошибка при создании периода")
    
    def show_error(self, message):
        error_dialog = MDDialog(
            title="Ошибка",
            text=message,
            buttons=[
                MDRaisedButton(
                    text="ОК",
                    on_release=lambda x: error_dialog.dismiss()
                ),
            ],
        )
        error_dialog.open()

class DayCard(MDCard):
    date_text = StringProperty("")
    
    def __init__(self, date, period_id, **kwargs):
        super().__init__(**kwargs)
        self.date = date
        self.period_id = period_id
        self.date_text = str(date.day)
        self.update_day_appearance()

    def update_day_appearance(self):
        """Обновляем внешний вид дня на основе суммы"""
        date_str = self.date.strftime("%Y-%m-%d")
        total, color_type, text, bg_color = db.get_day_summary(self.period_id, date_str)
        
        # Устанавливаем фон
        self.md_bg_color = bg_color
        
        # Устанавливаем текст суммы и оценки
        if total > 0:
            self.ids.amount_label.text = f"{total:.0f} руб\n{text}"
            # Меняем цвет текста в зависимости от фона для лучшей читаемости
            if color_type in ["red", "orange"]:
                self.ids.amount_label.theme_text_color = 'Primary'
            else:
                self.ids.amount_label.theme_text_color = 'Primary'
        else:
            self.ids.amount_label.text = "Нет работ"
            self.ids.amount_label.theme_text_color = 'Secondary'

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            root = self.get_root_window().children[0].children[0]
            if hasattr(root, 'open_day_input'):
                root.open_day_input(self.date)
            return True
        return super().on_touch_down(touch)

class ObjectCard(MDCard):
    object_name = StringProperty("")
    
    def __init__(self, object_name, dialog_content, **kwargs):
        super().__init__(**kwargs)
        self.object_name = object_name
        self.dialog_content = dialog_content
    
    def select_object(self):
        self.dialog_content.ids.object_field.text = self.object_name
        self.dialog_content.selected_object = self.object_name

class DayInputDialogContent(BoxLayout):
    def __init__(self, date, **kwargs):
        super().__init__(**kwargs)
        self.date = date
        self.selected_object = None
        self.selected_work_type = None
        self.current_work_days = []
        self.load_existing_data()
    
    def load_existing_data(self):
        """Загружаем существующие данные за день"""
        current_period = db.get_current_period()
        if current_period:
            self.current_work_days = db.get_work_days_by_date(current_period['id'], self.date.strftime("%Y-%m-%d"))
            self.update_objects_list()
    
    def show_objects_menu(self):
        """Показываем меню выбора объектов"""
        objects = db.get_all_objects()
        menu_items = []
        for obj in objects:
            item = {
                "text": obj['name'],
                "viewclass": "OneLineListItem",
                "on_release": lambda x=obj: self.select_object(x),
            }
            menu_items.append(item)
        
        self.objects_menu = MDDropdownMenu(
            caller=self.ids.object_field,
            items=menu_items,
            width_mult=4,
        )
        self.objects_menu.open()
    
    def select_object(self, obj):
        """Выбираем объект из меню"""
        self.selected_object = obj['name']
        self.ids.object_field.text = obj['name']
        self.objects_menu.dismiss()
    
    def show_new_object_dialog(self):
        """Диалог для создания нового объекта"""
        self.new_object_dialog = MDDialog(
            title="Новый объект",
            type="custom",
            content_cls=BoxLayout(
                orientation='vertical',
                spacing="15dp",
                size_hint_y=None,
                height="120dp"
            ),
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    on_release=lambda x: self.new_object_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="СОЗДАТЬ",
                    on_release=lambda x: self.create_new_object()
                ),
            ],
        )
        
        self.new_object_field = MDTextField(
            hint_text="Название объекта",
            size_hint_y=None,
            height="40dp"
        )
        self.new_object_dialog.content_cls.add_widget(self.new_object_field)
        self.new_object_dialog.open()
    
    def create_new_object(self):
        """Создаем новый объект"""
        object_name = self.new_object_field.text.strip()
        if object_name:
            db.create_object(object_name)
            self.selected_object = object_name
            self.ids.object_field.text = object_name
            self.new_object_dialog.dismiss()

    def show_work_types_menu(self):
        """Показываем улучшенное меню выбора видов работ с поиском"""
        work_types = db.execute_query_dict("SELECT id, name, price, unit FROM work_types ORDER BY name")
        
        # Создаем компактные пункты меню
        menu_items = []
        for work_type in work_types:
            # Компактный формат: название + цена/ед.изм
            display_text = f"{work_type['name']} - {work_type['price']:.2f}/{work_type['unit']}"
            item = {
                "text": display_text,
                "viewclass": "OneLineListItem",
                "height": 40,  # Компактная высота
                "on_release": lambda x=work_type: self.select_work_type(x),
            }
            menu_items.append(item)
        
        # Создаем меню с поиском
        self.work_types_menu = MDDropdownMenu(
            caller=self.ids.work_type_field,
            items=menu_items,
            width_mult=4,
            max_height=400,  # Ограничиваем высоту
        )
        
        # Включаем поиск по первым буквам
        self.ids.work_type_field.bind(
            on_text_validate=self.on_work_type_search,
            text=self.on_work_type_input
        )
        
        self.work_types_menu.open()

    def on_work_type_input(self, instance, value):
        """Обработка ввода текста в поле выбора работы"""
        if value and len(value) > 1:  # Если введено больше 1 символа
            self.filter_work_types(value)

    def on_work_type_search(self, instance):
        """Обработка поиска при нажатии Enter"""
        self.filter_work_types(instance.text)

    def filter_work_types(self, search_text):
        """Фильтрация видов работ по введенному тексту"""
        if not search_text.strip():
            # Если поиск пустой, показываем полное меню
            self.show_work_types_menu()
            return
        
        search_lower = search_text.lower().strip()
        work_types = db.execute_query_dict("SELECT id, name, price, unit FROM work_types ORDER BY name")
        
        # Фильтруем работы по введенному тексту
        filtered_work_types = [
            wt for wt in work_types 
            if search_lower in wt['name'].lower()
        ]
        
        # Создаем отфильтрованное меню
        menu_items = []
        for work_type in filtered_work_types:
            display_text = f"{work_type['name']} - {work_type['price']:.2f}/{work_type['unit']}"
            item = {
                "text": display_text,
                "viewclass": "OneLineListItem",
                "height": 40,
                "on_release": lambda x=work_type: self.select_work_type(x),
            }
            menu_items.append(item)
        
        # Показываем отфильтрованное меню
        if hasattr(self, 'work_types_menu'):
            self.work_types_menu.dismiss()
        
        self.work_types_menu = MDDropdownMenu(
            caller=self.ids.work_type_field,
            items=menu_items,
            width_mult=4,
            max_height=400,
        )
        self.work_types_menu.open()

    def select_work_type(self, work_type):
        """Выбираем вид работы из меню"""
        self.selected_work_type = work_type
        self.ids.work_type_field.text = work_type['name']
        if hasattr(self, 'work_types_menu'):
            self.work_types_menu.dismiss()
    
    def add_work_entry(self):
        """Добавляем запись о работе с автоматическим созданием вида работ при необходимости"""
        object_name = self.ids.object_field.text.strip()
        work_name = self.ids.work_type_field.text.strip()  # Получаем текст из поля
        quantity_text = self.ids.quantity_field.text.strip()
        
        if not object_name:
            self.show_error("Введите название объекта")
            return
        if not work_name:
            self.show_error("Введите название работы")
            return
        try:
            quantity = float(quantity_text)
            if quantity <= 0:
                self.show_error("Количество должно быть больше 0")
                return
        except ValueError:
            self.show_error("Введите корректное количество")
            return
        
        current_period = db.get_current_period()
        if not current_period:
            self.show_error("Нет активного периода")
            return
        
        try:
            # Шаг 1: Получаем или создаем вид работ
            work_type_id = db.get_work_type_id_by_name(work_name)
            
            # Если вид работ не найден - создаем новый
            if work_type_id is None:
                work_type_id = db.create_work_type_if_not_exists(work_name)
                
            if work_type_id is None:
                self.show_error("Не удалось создать вид работ")
                return
            
            # Шаг 2: Получаем или создаем рабочий день
            work_day = db.get_work_day(current_period['id'], self.date.strftime("%Y-%m-%d"), object_name)
            if not work_day:
                work_day = db.create_work_day(current_period['id'], self.date.strftime("%Y-%m-%d"), object_name)
            
            # Шаг 3: Добавляем работу
            db.add_work_entry(work_day['id'], work_type_id, quantity)
            
            # Шаг 4: Обновляем интерфейс
            self.load_existing_data()
            self.ids.quantity_field.text = ""
            self.ids.work_type_field.text = ""  # Очищаем поле работы
            
            self.show_success("Работа успешно добавлена!")
            
            # Обновляем выпадающий список видов работ
            self.update_work_types_dropdown()
            
        except Exception as e:
            print(f"Ошибка при добавлении работы: {e}")
            self.show_error(f"Ошибка: {str(e)}")
    
    def update_work_types_dropdown(self):
        """Обновляет список видов работ в выпадающем списке"""
        try:
            work_types = db.get_work_types()
            
            # Очищаем текущие значения
            if hasattr(self, 'work_types_menu'):
                self.work_types_menu.dismiss()
            
        except Exception as e:
            print(f"Ошибка при обновлении списка видов работ: {e}")
    
    def update_objects_list(self):
        """Обновляем список объектов за день"""
        objects_list = self.ids.objects_list
        objects_list.clear_widgets()
        
        for work_day in self.current_work_days:
            object_card = ObjectCard(work_day['object_name'], self)
            objects_list.add_widget(object_card)
        
        self.update_works_list()
    
    def update_works_list(self):
        """Обновляем список всех работ за день"""
        works_list = self.ids.works_list
        works_list.clear_widgets()
        total_day = 0
        
        for work_day in self.current_work_days:
            works = db.get_work_entries(work_day['id'])
            if works:
                object_header = MDLabel(
                    text=f"Объект: {work_day['object_name']}",
                    font_style='Subtitle2',
                    size_hint_y=None,
                    height="30dp",
                    theme_text_color='Primary'
                )
                works_list.add_widget(object_header)
                
                object_total = 0
                for work in works:
                    work_total = work['quantity'] * work['price']
                    object_total += work_total
                    
                    work_card = MDCard(
                        orientation='horizontal',
                        size_hint_y=None,
                        height="40dp",
                        padding="10dp",
                        spacing="10dp"
                    )
                    
                    work_card.add_widget(MDLabel(
                        text=f"{work['work_type_name']}",
                        size_hint_x=0.5,
                        theme_text_color='Primary'
                    ))
                    
                    work_card.add_widget(MDLabel(
                        text=f"{work['quantity']} {work['unit']}",
                        size_hint_x=0.2,
                        theme_text_color='Secondary'
                    ))
                    
                    work_card.add_widget(MDLabel(
                        text=f"{work_total:.2f} руб",
                        size_hint_x=0.3,
                        theme_text_color='Primary'
                    ))
                    
                    works_list.add_widget(work_card)
                
                object_total_card = MDCard(
                    orientation='horizontal',
                    size_hint_y=None,
                    height="35dp",
                    padding="10dp",
                    md_bg_color=[0.9, 0.9, 1, 1]
                )
                
                object_total_card.add_widget(MDLabel(
                    text=f"Итого по объекту:",
                    size_hint_x=0.7,
                    theme_text_color='Primary'
                ))
                
                object_total_card.add_widget(MDLabel(
                    text=f"{object_total:.2f} руб",
                    size_hint_x=0.3,
                    theme_text_color='Primary'
                ))
                
                works_list.add_widget(object_total_card)
                total_day += object_total
        
        if total_day > 0:
            day_total_card = MDCard(
                orientation='horizontal',
                size_hint_y=None,
                height="40dp",
                padding="10dp",
                md_bg_color=[0.8, 0.8, 1, 1]
            )
            
            day_total_card.add_widget(MDLabel(
                text="ОБЩИЙ ИТОГ ЗА ДЕНЬ:",
                size_hint_x=0.7,
                theme_text_color='Primary',
                bold=True
            ))
            
            day_total_card.add_widget(MDLabel(
                text=f"{total_day:.2f} руб",
                size_hint_x=0.3,
                theme_text_color='Primary',
                bold=True
            ))
            
            works_list.add_widget(day_total_card)
    
    def show_error(self, message):
        """Показываем сообщение об ошибке"""
        error_dialog = MDDialog(
            title="Ошибка",
            text=message,
            buttons=[
                MDRaisedButton(
                    text="ОК",
                    on_release=lambda x: error_dialog.dismiss()
                ),
            ],
        )
        error_dialog.open()
    
    def show_success(self, message):
        """Показываем сообщение об успехе"""
        success_dialog = MDDialog(
            title="Успешно",
            text=message,
            buttons=[
                MDRaisedButton(
                    text="ОК",
                    on_release=lambda x: success_dialog.dismiss()
                ),
            ],
        )
        success_dialog.open()

class CurrentPeriodScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None
        self.confirm_dialog = None
        self.current_period_id = None
    
    def on_enter(self):
        self.check_current_period()
    
    def go_back(self):
        self.manager.current = 'main'
    
    def check_current_period(self):
        """Проверяем и устанавливаем текущий период"""
        current_period = db.get_current_period()
        
        if current_period:
            self.current_period_id = current_period['id']
            self.update_period_info(current_period)
            self.create_calendar()
            
            # Если период был закрытым, показываем уведомление
            if current_period.get('end_date'):
                self.show_editing_notification(current_period)
        else:
            self.ids.period_info.text = "Нет активного периода"
            self.ids.calendar_container.clear_widgets()
    
    def update_period_info(self, period):
        """Обновляем информацию о текущем периоде"""
        start_date = datetime.strptime(period['start_date'], "%Y-%m-%d")
        
        if period.get('end_date'):
            end_date = datetime.strptime(period['end_date'], "%Y-%m-%d")
            period_text = f"{start_date.strftime('%d.%m.%Y')} - {end_date.strftime('%d.%m.%Y')}"
        else:
            period_text = f"С {start_date.strftime('%d.%m.%Y')} (открыт)"
        
        if period.get('name'):
            period_text = f"{period['name']}\n{period_text}"
        
        self.ids.period_info.text = period_text
    
    def show_editing_notification(self, period):
        """Показываем уведомление о редактировании закрытого периода"""
        start_date = datetime.strptime(period['start_date'], "%Y-%m-%d")
        end_date = datetime.strptime(period['end_date'], "%Y-%m-%d")
        
        works = db.get_period_works(period['id'])
        total_works = len(works)
        total_amount = sum(work['total'] for work in works)
        
        notification = MDDialog(
            title="Редактирование периода",
            text=f"Вы редактируете закрытый период:\n{start_date.strftime('%d.%m.%Y')} - {end_date.strftime('%d.%m.%Y')}\n\nРабот в периоде: {total_works}\nОбщая сумма: {total_amount:.2f} руб\n\nВсе изменения будут сохранены.",
            buttons=[
                MDRaisedButton(
                    text="ПОНЯТНО",
                    on_release=lambda x: notification.dismiss()
                ),
            ],
        )
        notification.open()
    
    def show_create_period_dialog(self):
        """Показывает диалог создания нового периода"""
        content = CreatePeriodDialogContent(self)
        self.dialog = MDDialog(
            title="Создать новый период",
            type="custom",
            content_cls=content,
            size_hint=(0.8, 0.8)
        )
        content.dialog = self.dialog
        self.dialog.open()
    
    def show_success(self, message):
        """Показываем сообщение об успехе"""
        success_dialog = MDDialog(
            title="Успешно",
            text=message,
            buttons=[
                MDRaisedButton(
                    text="ОК",
                    on_release=lambda x: success_dialog.dismiss()
                ),
            ],
        )
        success_dialog.open()
    
    def create_calendar(self):
        """Создаем календарь для текущего периода с цветовой системой"""
        container = self.ids.calendar_container
        container.clear_widgets()
        
        if not self.current_period_id:
            return
        
        current_period = db.get_period_by_id(self.current_period_id)
        if not current_period:
            return
        
        start_date = datetime.strptime(current_period['start_date'], "%Y-%m-%d")
        
        # Определяем конечную дату периода
        if current_period.get('end_date'):
            end_date = datetime.strptime(current_period['end_date'], "%Y-%m-%d")
        else:
            # Для открытого периода - используем текущую дату + 30 дней
            end_date = datetime.now() + timedelta(days=30)
        
        # Создаем календарь для каждого месяца в периоде
        current_month = start_date.replace(day=1)
        while current_month <= end_date:
            # Заголовок месяца
            month_label = MDLabel(
                text=current_month.strftime("%B %Y").upper(),
                halign='center',
                font_style='H5',
                size_hint_y=None,
                height="50dp"
            )
            container.add_widget(month_label)
            
            # Сетка календаря
            calendar_grid = GridLayout(cols=7, spacing="5dp", size_hint_y=None)
            calendar_grid.bind(minimum_height=calendar_grid.setter('height'))
            
            # Дни недели
            days_of_week = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
            for day in days_of_week:
                day_label = MDLabel(
                    text=day,
                    halign='center',
                    font_style='Caption',
                    size_hint_y=None,
                    height="30dp"
                )
                calendar_grid.add_widget(day_label)
            
            # Пустые ячейки до первого дня месяца
            first_day = current_month.replace(day=1)
            first_weekday = first_day.weekday()
            for _ in range(first_weekday):
                calendar_grid.add_widget(BoxLayout(size_hint_y=None, height="100dp"))
            
            # Дни месяца
            current_day = first_day
            while current_day.month == current_month.month and current_day <= end_date:
                # Создаем карточку дня с передачей period_id
                day_card = DayCard(current_day, self.current_period_id)
                calendar_grid.add_widget(day_card)
                current_day += timedelta(days=1)
            
            container.add_widget(calendar_grid)
            
            # Следующий месяц
            if current_month.month == 12:
                current_month = current_month.replace(year=current_month.year + 1, month=1, day=1)
            else:
                current_month = current_month.replace(month=current_month.month + 1, day=1)
        
        # ДОБАВЛЯЕМ ПУСТОЙ ПРОМЕЖУТОК перед легендой
        spacer = BoxLayout(size_hint_y=None, height="30dp")
        container.add_widget(spacer)
        
        # ЛЕГЕНДА ЦВЕТОВ - ПЕРЕНЕСЕНА ПОД КАЛЕНДАРЬ С УМЕНЬШЕННЫМИ ИНДИКАТОРАМИ
        legend_card = MDCard(
            orientation='vertical',
            size_hint_y=None,
            height="100dp",
            padding="15dp",
            spacing="8dp",
            elevation=4,
            radius="12dp"
        )
        
        legend_title = MDLabel(
            text="Легенда цветов (сумма за день):",
            font_style='Subtitle1',
            halign='center',
            size_hint_y=None,
            height="25dp",
            bold=True
        )
        legend_card.add_widget(legend_title)
        
        legend_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height="50dp",
            spacing="12dp"
        )
        
        colors_info = [
            ("< 3500", "Плохо", [1, 0.7, 0.7, 0.8]),
            ("< 4600", "Можно лучше", [1, 0.8, 0.6, 0.8]),
            ("< 5500", "Не плохо", [0.7, 0.9, 0.7, 0.8]),
            ("5500+", "Отлично!", [1, 0.9, 0.3, 0.9])
        ]
        
        for amount, text, color in colors_info:
            legend_item = BoxLayout(
                orientation='vertical',
                size_hint_x=None,
                width="85dp",
                spacing="3dp"
            )
            
            # УМЕНЬШЕННЫЕ ЦВЕТОВЫЕ ИНДИКАТОРЫ (25dp вместо 35dp)
            color_indicator = MDCard(
                size_hint=(None, None),
                size=("25dp", "25dp"),
                md_bg_color=color,
                radius="6dp",
                elevation=2
            )
            
            amount_label = MDLabel(
                text=amount,
                font_style='Caption',
                halign='center',
                size_hint_y=None,
                height="18dp",
                font_size='10sp',
                bold=True
            )
            
            text_label = MDLabel(
                text=text,
                font_style='Caption',
                halign='center',
                size_hint_y=None,
                height="18dp",
                font_size='9sp'
            )
            
            legend_item.add_widget(color_indicator)
            legend_item.add_widget(amount_label)
            legend_item.add_widget(text_label)
            legend_layout.add_widget(legend_item)
        
        legend_card.add_widget(legend_layout)
        container.add_widget(legend_card)
        
        # ДОБАВЛЯЕМ ЕЩЕ ОДИН ПУСТОЙ ПРОМЕЖУТОК после легенды
        bottom_spacer = BoxLayout(size_hint_y=None, height="20dp")
        container.add_widget(bottom_spacer)
    
    def open_day_input(self, date):
        """Открываем диалог ввода работ за день"""
        content = DayInputDialogContent(date)
        self.dialog = MDDialog(
            title=f"Работы за {date.strftime('%d.%m.%Y')}",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="ЗАКРЫТЬ",
                    on_release=lambda x: self.close_dialog()
                ),
            ],
            size_hint=(0.9, 0.9)
        )
        self.dialog.open()
    
    def close_dialog(self):
        """Закрываем диалог и обновляем календарь"""
        if self.dialog:
            self.dialog.dismiss()
        self.create_calendar()

    def close_period_confirmation(self):
        """Подтверждение закрытия периода"""
        if not self.current_period_id:
            self.show_error("Нет активного периода для закрытия")
            return
            
        self.confirm_dialog = MDDialog(
            title="Закрыть период?",
            text="Вы уверены, что хотите закрыть текущий период?",
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    on_release=lambda x: self.confirm_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="ЗАКРЫТЬ",
                    on_release=lambda x: self.close_period()
                ),
            ],
        )
        self.confirm_dialog.open()

    def close_period(self):
        """Закрываем текущий период"""
        if not self.current_period_id:
            return
        
        current_period = db.get_period_by_id(self.current_period_id)
        if not current_period:
            return
        
        db.close_period(self.current_period_id)
        
        if self.confirm_dialog:
            self.confirm_dialog.dismiss()
        
        self.show_success("Период успешно закрыт!")
        self.check_current_period()
    
    def show_error(self, message):
        """Показываем сообщение об ошибке"""
        error_dialog = MDDialog(
            title="Ошибка",
            text=message,
            buttons=[
                MDRaisedButton(
                    text="ОК",
                    on_release=lambda x: error_dialog.dismiss()
                ),
            ],
        )
        error_dialog.open()