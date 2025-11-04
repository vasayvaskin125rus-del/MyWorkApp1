from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, NumericProperty
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.textfield import MDTextField
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.list import OneLineListItem
from kivymd.toast import toast
from datetime import datetime
import os
from database import db

Builder.load_string("""
<PeriodCard>:
    orientation: 'vertical'
    size_hint_y: None
    height: "140dp"
    padding: "15dp"
    spacing: "5dp"
    elevation: 2
    md_bg_color: 0.95, 0.95, 0.95, 1
    
    MDBoxLayout:
        orientation: 'horizontal'
        size_hint_y: None
        height: "40dp"
        
        MDLabel:
            id: period_name
            text: ""
            font_style: 'H6'
            theme_text_color: 'Primary'
            size_hint_x: 0.7
            bold: True
        
        MDBoxLayout:
            orientation: 'horizontal'
            size_hint_x: 0.3
            spacing: "5dp"
            
            MDIconButton:
                icon: "eye"
                theme_text_color: "Primary"
                size_hint: None, None
                size: "40dp", "40dp"
                on_release: root.show_details()
                
            MDIconButton:
                icon: "delete"
                theme_text_color: "Error"
                size_hint: None, None
                size: "40dp", "40dp"
                on_release: root.delete_period()
    
    MDLabel:
        id: period_dates
        text: ""
        font_style: 'Body1'
        theme_text_color: 'Secondary'
        size_hint_y: None
        height: "25dp"
    
    MDBoxLayout:
        orientation: 'horizontal'
        size_hint_y: None
        height: "25dp"
        spacing: "10dp"
        
        MDLabel:
            id: work_days
            text: ""
            font_style: 'Body2'
            theme_text_color: 'Secondary'
        
        MDLabel:
            id: total_amount
            text: ""
            font_style: 'Body2'
            theme_text_color: 'Secondary'
    
    MDBoxLayout:
        orientation: 'horizontal'
        size_hint_y: None
        height: "25dp"
        spacing: "10dp"
        
        MDLabel:
            id: salary_person
            text: ""
            font_style: 'Body2'
            theme_text_color: 'Primary'
            bold: True
        
        MDLabel:
            id: salary_total
            text: ""
            font_style: 'Body2'
            theme_text_color: 'Primary'
            bold: True

<GroupedWorkItem>:
    orientation: 'horizontal'
    spacing: "10dp"
    size_hint_y: None
    height: "50dp"
    padding: "5dp"
    
    MDLabel:
        text: root.work_type_name
        size_hint_x: 0.3
        theme_text_color: 'Primary'
        bold: True
    
    MDTextField:
        id: total_quantity_input
        hint_text: "Количество"
        text: str(root.total_quantity)
        input_filter: 'float'
        size_hint_x: 0.25
        on_text_validate: root.save_group_quantity()
    
    MDLabel:
        text: root.unit
        size_hint_x: 0.15
        theme_text_color: 'Secondary'
        halign: 'center'
    
    MDLabel:
        text: f"{root.total_amount:.2f} руб"
        size_hint_x: 0.2
        theme_text_color: 'Primary'
        halign: 'right'
        bold: True
    
    MDIconButton:
        icon: "delete"
        theme_text_color: "Error"
        size_hint_x: 0.1
        on_release: root.delete_work_group()

<AddWorkDialog>:
    orientation: 'vertical'
    spacing: "15dp"
    padding: "10dp"
    size_hint_y: None
    height: "200dp"
    
    MDLabel:
        text: "Добавить работу"
        font_style: 'H6'
        halign: 'center'
        size_hint_y: None
        height: "40dp"
    
    MDTextField:
        id: work_type_input
        hint_text: "Выберите вид работы"
        size_hint_y: None
        height: "50dp"
        on_focus: if self.focus: root.show_work_types_menu()
        on_text: root.on_text_changed(self.text)
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: "10dp"
        size_hint_y: None
        height: "50dp"
        
        MDTextField:
            id: quantity_input
            hint_text: "Количество"
            input_filter: 'float'
            size_hint_x: 0.6
        
        MDRaisedButton:
            text: "Добавить"
            size_hint_x: 0.4
            on_release: root.add_work()

<PeriodDetailsDialog>:
    orientation: 'vertical'
    spacing: "15dp"
    size_hint_y: None
    height: "600dp"
    
    MDLabel:
        text: root.period_title
        font_style: 'H5'
        halign: 'center'
        size_hint_y: None
        height: "40dp"
    
    MDLabel:
        text: root.salary_info
        font_style: 'Subtitle1'
        theme_text_color: 'Primary'
        size_hint_y: None
        height: "80dp"
    
    ScrollView:
        MDBoxLayout:
            id: works_container
            orientation: 'vertical'
            spacing: "5dp"
            adaptive_height: True
            padding: "5dp"
    
    MDBoxLayout:
        size_hint_y: None
        height: "50dp"
        spacing: "10dp"
        padding: "5dp"
        
        MDRaisedButton:
            text: "Экспорт"
            icon: "export"
            on_release: root.show_export_dialog()
            size_hint_x: 0.5
        
        MDFlatButton:
            text: "Закрыть"
            on_release: root.close_dialog()
            size_hint_x: 0.5

<ClosedPeriodsScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "Закрытые периоды"
            elevation: 10
            left_action_items: [['arrow-left', lambda x: root.go_back()]]
        
        ScrollView:
            do_scroll_x: False
            
            MDBoxLayout:
                id: periods_container
                orientation: 'vertical'
                padding: "10dp"
                spacing: "10dp"
                adaptive_height: True
                size_hint_y: None
""")


class PeriodCard(MDCard):
    def __init__(self, period, parent_screen, **kwargs):
        super().__init__(**kwargs)
        self.period = period
        self.parent_screen = parent_screen
        self.setup_card()
    
    def setup_card(self):
        """Настройка данных карточки"""
        try:
            # Получаем данные периода
            period_data = self.period
            
            # Расчет зарплаты
            salary_data = db.calculate_salary(period_data['id'])
            period_summary = db.get_period_summary(period_data['id'])
            
            # Устанавливаем данные в элементы интерфейса
            self.ids.period_name.text = period_data.get('name', 'Период')
            self.ids.period_dates.text = f"{period_data['start_date']} - {period_data['end_date']}"
            self.ids.work_days.text = f"Дней: {period_summary['work_days']}"
            self.ids.total_amount.text = f"Сумма: {salary_data['total_amount']:.0f} руб"
            self.ids.salary_person.text = f"На чел: {salary_data['total_per_person']:.0f} руб"
            self.ids.salary_total.text = f"На двоих: {salary_data['total_for_both']:.0f} руб"
            
        except Exception as e:
            print(f"Ошибка при создании карточки периода: {e}")
            # Устанавливаем значения по умолчанию при ошибке
            self.ids.period_name.text = "Ошибка загрузки"
            self.ids.period_dates.text = "Нет данных"
    
    def show_details(self):
        """Показать детали периода"""
        if self.parent_screen:
            self.parent_screen.show_period_details(self.period)
    
    def delete_period(self):
        """Удалить период"""
        def confirm_delete(instance):
            try:
                print(f"Пытаемся удалить период ID: {self.period['id']}")
                success = db.delete_period(self.period['id'])
                print(f"Результат удаления: {success}")
                
                if success:
                    toast("Период успешно удален")
                    # Даем небольшую задержку перед обновлением
                    from kivy.clock import Clock
                    Clock.schedule_once(lambda dt: self.parent_screen.load_periods(), 0.1)
                else:
                    toast("Ошибка при удалении периода")
                    
                dialog.dismiss()
                
            except Exception as e:
                print(f"Исключение при удалении периода: {e}")
                toast(f"Ошибка: {str(e)}")
                dialog.dismiss()
        
        dialog = MDDialog(
            title="Удалить период",
            text="ВНИМАНИЕ! Все данные периода будут удалены. Это действие нельзя отменить.",
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDFlatButton(
                    text="Удалить",
                    theme_text_color="Error",
                    on_release=confirm_delete
                ),
            ],
        )
        dialog.open()


class GroupedWorkItem(BoxLayout):
    work_type_name = StringProperty("")
    total_quantity = NumericProperty(0)
    total_amount = NumericProperty(0)
    unit = StringProperty("")
    
    def __init__(self, work_type_name, works, period_id, parent_dialog, **kwargs):
        super().__init__(**kwargs)
        self.work_type_name = work_type_name
        self.works = works
        self.period_id = period_id
        self.parent_dialog = parent_dialog
        
        self.total_quantity = sum(work['quantity'] for work in works)
        self.total_amount = sum(work['total'] for work in works)
        self.unit = works[0]['unit'] if works else ""
    
    def save_group_quantity(self):
        try:
            new_total_quantity = float(self.ids.total_quantity_input.text)
            if new_total_quantity == self.total_quantity:
                return
                
            # Обновляем все работы этой группы
            if self.total_quantity > 0:
                ratio = new_total_quantity / self.total_quantity
            else:
                ratio = 1
            
            for work in self.works:
                new_quantity = work['quantity'] * ratio
                db.update_work_quantity(work['work_entry_id'], new_quantity)
            
            self.parent_dialog.refresh_data()
            toast("Количество обновлено")
            
        except ValueError:
            toast("Введите корректное число")
    
    def delete_work_group(self):
        def confirm_delete(instance):
            for work in self.works:
                db.delete_work_entry(work['work_entry_id'])
            dialog.dismiss()
            self.parent_dialog.refresh_data()
            toast("Работы удалены")
        
        dialog = MDDialog(
            title="Удаление работ",
            text=f"Удалить все работы '{self.work_type_name}'?",
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: dialog.dismiss()
                ),
                MDFlatButton(
                    text="Удалить",
                    theme_text_color="Error",
                    on_release=confirm_delete
                ),
            ],
        )
        dialog.open()


class AddWorkDialog(BoxLayout):
    def __init__(self, object_name, period_id, parent_dialog, **kwargs):
        super().__init__(**kwargs)
        self.object_name = object_name
        self.period_id = period_id
        self.parent_dialog = parent_dialog
        self.work_types_menu = None
        self.selected_work_type = None
        self.all_work_types = []
        self.load_work_types()
    
    def load_work_types(self):
        """Загружаем все виды работ один раз"""
        self.all_work_types = db.get_work_types()
    
    def on_text_changed(self, text):
        """Обработка изменения текста в поле ввода"""
        if text and len(text.strip()) > 0:
            self.filter_and_show_menu(text.strip())
        elif text == "":
            # Если поле очищено, закрываем меню
            if self.work_types_menu:
                self.work_types_menu.dismiss()
    
    def filter_and_show_menu(self, search_text):
        """Фильтруем и показываем меню"""
        search_lower = search_text.lower()
        
        # Фильтруем работы по введенному тексту
        filtered_work_types = [
            wt for wt in self.all_work_types 
            if search_lower in wt['name'].lower()
        ]
        
        # Создаем пункты меню
        menu_items = []
        for work_type in filtered_work_types:
            display_text = f"{work_type['name']} - {work_type['price']:.2f}/{work_type['unit']}"
            item = {
                "text": display_text,
                "viewclass": "OneLineListItem",
                "height": 44,
                "on_release": lambda x=work_type: self.select_work_type(x),
            }
            menu_items.append(item)
        
        # Закрываем старое меню если открыто
        if self.work_types_menu:
            self.work_types_menu.dismiss()
        
        # Создаем новое меню с отфильтрованными данными
        self.work_types_menu = MDDropdownMenu(
            caller=self.ids.work_type_input,
            items=menu_items,
            position="bottom",
            width_mult=4,
            max_height=300,
        )
        
        # Показываем меню только если есть результаты
        if menu_items:
            self.work_types_menu.open()
    
    def show_work_types_menu(self):
        """Показываем полное меню при фокусе на поле"""
        self.filter_and_show_menu("")
    
    def select_work_type(self, work_type):
        """Выбираем вид работы"""
        self.selected_work_type = work_type
        self.ids.work_type_input.text = work_type['name']
        if self.work_types_menu:
            self.work_types_menu.dismiss()
    
    def add_work(self):
        if not self.selected_work_type:
            toast("Выберите вид работы")
            return
        
        try:
            quantity_text = self.ids.quantity_input.text.strip()
            if not quantity_text:
                toast("Введите количество")
                return
                
            quantity = float(quantity_text)
            if quantity <= 0:
                toast("Введите положительное количество")
                return
        except ValueError:
            toast("Введите корректное количество")
            return
        
        # Добавляем работу в базу данных
        success = db.add_work_to_period(
            period_id=self.period_id,
            object_name=self.object_name,
            work_type_id=self.selected_work_type['id'],
            quantity=quantity,
            date=datetime.now().strftime("%Y-%m-%d")
        )
        
        if success:
            toast("Работа добавлена")
            if hasattr(self, 'dialog'):
                self.dialog.dismiss()
            self.parent_dialog.refresh_data()
        else:
            toast("Ошибка при добавлении работы")


class PeriodDetailsDialog(BoxLayout):
    period_title = StringProperty("")
    salary_info = StringProperty("")
    
    def __init__(self, period, parent_screen, **kwargs):
        super().__init__(**kwargs)
        self.period = period
        self.parent_screen = parent_screen
        self.dialog = None
        self.load_period_data()
    
    def load_period_data(self):
        start_date = datetime.strptime(self.period['start_date'], "%Y-%m-%d")
        end_date = datetime.strptime(self.period['end_date'], "%Y-%m-%d")
        
        self.period_title = f"Период: {start_date.strftime('%d.%m.%Y')} - {end_date.strftime('%d.%m.%Y')}"
        self.refresh_data()
    
    def refresh_data(self):
        self.update_salary_info()
        self.load_works()
    
    def update_salary_info(self):
        salary_data = db.calculate_salary(self.period['id'])
        
        self.salary_info = f"""Общая сумма: {salary_data['total_amount']:.2f} руб
Рабочих дней: {salary_data['work_days']}
Оклад: {salary_data['salary_base']:.2f} руб
Сметная часть: {salary_data['final_salary_part']:.2f} руб
На человека: {salary_data['total_per_person']:.2f} руб
На двоих: {salary_data['total_for_both']:.2f} руб"""
    
    def load_works(self):
        works = db.get_period_works(self.period['id'])
        works_container = self.ids.works_container
        works_container.clear_widgets()
        
        works_by_object = {}
        for work in works:
            object_name = work['object_name']
            if object_name not in works_by_object:
                works_by_object[object_name] = []
            works_by_object[object_name].append(work)
        
        for object_name in sorted(works_by_object.keys()):
            # Заголовок объекта
            object_header = BoxLayout(
                orientation='horizontal',
                size_hint_y=None,
                height="40dp"
            )
            
            object_label = MDLabel(
                text=f"Объект: {object_name}",
                font_style='H6',
                theme_text_color='Primary',
                size_hint_x=0.8
            )
            object_header.add_widget(object_label)
            
            add_button = MDIconButton(
                icon="plus",
                theme_text_color="Primary",
                size_hint_x=0.2,
                on_release=lambda x, obj=object_name: self.add_work_to_object(obj)
            )
            object_header.add_widget(add_button)
            
            works_container.add_widget(object_header)
            
            # Группируем работы по типам
            works_by_type = {}
            for work in works_by_object[object_name]:
                work_type_name = work['work_type_name']
                if work_type_name not in works_by_type:
                    works_by_type[work_type_name] = []
                works_by_type[work_type_name].append(work)
            
            # Добавляем сгруппированные работы
            for work_type_name in sorted(works_by_type.keys()):
                type_works = works_by_type[work_type_name]
                
                grouped_item = GroupedWorkItem(
                    work_type_name=work_type_name,
                    works=type_works,
                    period_id=self.period['id'],
                    parent_dialog=self
                )
                works_container.add_widget(grouped_item)
            
            # Разделитель между объектами
            separator = MDLabel(
                text="",
                size_hint_y=None,
                height="10dp"
            )
            works_container.add_widget(separator)
    
    def add_work_to_object(self, object_name):
        content = AddWorkDialog(object_name, self.period['id'], self)
        dialog = MDDialog(
            title=f"Добавить работу к объекту '{object_name}'",
            type="custom",
            content_cls=content,
        )
        content.dialog = dialog
        dialog.open()
    
    def close_dialog(self):
        if self.dialog:
            self.dialog.dismiss()
    
    def show_export_dialog(self):
        """Показывает диалог экспорта"""
        def export_excel(instance):
            dialog.dismiss()
            self.export_to_excel()
        
        def export_word(instance):
            dialog.dismiss()
            self.export_to_word()
        
        dialog = MDDialog(
            title="Экспорт отчета",
            text="Выберите формат для экспорта:",
            buttons=[
                MDFlatButton(
                    text="Excel (.xlsx)",
                    on_release=export_excel
                ),
                MDRaisedButton(
                    text="Word (.docx)", 
                    on_release=export_word
                ),
            ],
        )
        dialog.open()
    
    def export_to_excel(self):
        """Экспорт в Excel"""
        try:
            # Импортируем генератор Excel
            from excel_reports.excel_generator import excel_generator
            
            # Генерируем имя файла
            start_date = datetime.strptime(self.period['start_date'], "%Y-%m-%d")
            end_date = datetime.strptime(self.period['end_date'], "%Y-%m-%d")
            filename = f"отчет_{start_date.strftime('%d.%m.%Y')}_{end_date.strftime('%d.%m.%Y')}.xlsx"
            filepath = os.path.join(os.getcwd(), filename)
            
            # Генерируем отчет
            result_path = excel_generator.generate_period_report(self.period['id'], filepath)
            toast(f"Отчет сохранен: {filename}")
            
        except Exception as e:
            toast(f"Ошибка экспорта в Excel: {str(e)}")
    
    def export_to_word(self):
        """Экспорт в Word"""
        try:
            # Импортируем генератор Word
            from word_reports.word_generator import word_generator
            
            # Генерируем имя файла
            start_date = datetime.strptime(self.period['start_date'], "%Y-%m-%d")
            end_date = datetime.strptime(self.period['end_date'], "%Y-%m-%d")
            filename = f"отчет_{start_date.strftime('%d.%m.%Y')}_{end_date.strftime('%d.%m.%Y')}.docx"
            filepath = os.path.join(os.getcwd(), filename)
            
            # Генерируем отчет
            result_path = word_generator.generate_period_report(self.period['id'], filepath)
            toast(f"Отчет сохранен: {filename}")
            
        except Exception as e:
            toast(f"Ошибка экспорта в Word: {str(e)}")


class ClosedPeriodsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None
    
    def on_enter(self, *args):
        """Вызывается при входе на экран"""
        self.load_periods()
    
    def on_pre_enter(self, *args):
        """Вызывается перед входом на экран"""
        self.load_periods()
    
    def load_periods(self):
        """Загрузка закрытых периодов"""
        try:
            container = self.ids.periods_container
            container.clear_widgets()
            container.height = 0
            
            periods = db.get_closed_periods()
            print(f"Загружено периодов: {len(periods)}")
            
            if not periods:
                self.show_empty_state()
                return
            
            # Добавляем карточки периодов
            for period in periods:
                period_card = PeriodCard(period, self)
                container.add_widget(period_card)
                container.height += period_card.height + 10  # + spacing
            
        except Exception as e:
            print(f"Ошибка при загрузке периодов: {e}")
            self.show_error_state()
    
    def show_empty_state(self):
        """Показ состояния когда нет периодов"""
        container = self.ids.periods_container
        
        empty_box = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height="200dp",
            padding="50dp",
            spacing="20dp"
        )
        
        empty_label = MDLabel(
            text="Нет закрытых периодов",
            halign="center",
            theme_text_color="Secondary",
            font_style="H5",
            size_hint_y=None,
            height="50dp"
        )
        
        empty_subtitle = MDLabel(
            text="Закрытые периоды появятся здесь после закрытия текущего периода",
            halign="center",
            theme_text_color="Hint",
            font_style="Body1",
            size_hint_y=None,
            height="40dp"
        )
        
        empty_box.add_widget(empty_label)
        empty_box.add_widget(empty_subtitle)
        container.add_widget(empty_box)
        container.height = empty_box.height
    
    def show_error_state(self):
        """Показ состояния ошибки"""
        container = self.ids.periods_container
        
        error_box = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height="150dp",
            padding="50dp",
            spacing="20dp"
        )
        
        error_label = MDLabel(
            text="Ошибка загрузки",
            halign="center",
            theme_text_color="Error",
            font_style="H5",
            size_hint_y=None,
            height="50dp"
        )
        
        retry_button = MDRaisedButton(
            text="Повторить",
            size_hint=(None, None),
            size=("120dp", "40dp"),
            on_release=lambda x: self.load_periods()
        )
        retry_button.pos_hint = {'center_x': 0.5}
        
        error_box.add_widget(error_label)
        error_box.add_widget(retry_button)
        container.add_widget(error_box)
        container.height = error_box.height
    
    def show_period_details(self, period):
        """Показать детали периода"""
        content = PeriodDetailsDialog(period, self)
        self.dialog = MDDialog(
            title="Детали периода",
            type="custom",
            content_cls=content,
            size_hint=(0.95, 0.9)
        )
        content.dialog = self.dialog
        self.dialog.open()
    
    def go_back(self):
        """Возврат на главный экран"""
        try:
            self.manager.current = 'main'
        except Exception as e:
            print(f"Ошибка при переходе назад: {e}")
            toast("Ошибка перехода")