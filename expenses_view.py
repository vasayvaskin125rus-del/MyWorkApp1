from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.properties import StringProperty, NumericProperty, BooleanProperty
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.textfield import MDTextField
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.list import MDList
from kivy.metrics import dp
from datetime import datetime
from database import db

Builder.load_string("""
<ExpensesScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "Учет расходов из личного бюджета"
            elevation: 10
            left_action_items: [['arrow-left', lambda x: root.go_back()]]
            right_action_items: [['plus', lambda x: root.show_add_expense_dialog()]]
        
        MDBoxLayout:
            orientation: 'horizontal'
            size_hint_y: None
            height: "60dp"
            padding: "10dp"
            spacing: "10dp"
            
            MDRaisedButton:
                text: "Добавить расход"
                on_release: root.show_add_expense_dialog()
                
            MDLabel:
                text: "Общая сумма: {} руб".format(root.total_amount)
                halign: 'center'
                bold: True
                
            MDLabel:
                text: "Компенсация: {} руб".format(root.compensated_amount)
                halign: 'center'
                bold: True
        
        ScrollView:
            MDList:
                id: expenses_list
                padding: "10dp"
                spacing: "10dp"

<ExpenseCard>:
    orientation: 'horizontal'
    size_hint_y: None
    height: "80dp"
    padding: "10dp"
    spacing: "15dp"
    
    MDLabel:
        text: root.expense_name
        size_hint_x: 0.35
        halign: 'left'
        valign: 'center'
        bold: True
    
    MDLabel:
        text: root.expense_date
        size_hint_x: 0.15
        halign: 'center'
        valign: 'center'
    
    MDLabel:
        text: root.expense_amount
        size_hint_x: 0.2
        halign: 'center'
        valign: 'center'
        bold: True
        theme_text_color: 'Primary'
    
    MDCheckbox:
        id: compensation_check
        size_hint_x: 0.1
        active: root.is_compensated
        on_active: root.toggle_compensation(self.active)
    
    MDRaisedButton:
        text: "Сохранить"
        size_hint_x: 0.1
        on_release: root.save_changes()
        theme_text_color: 'Custom'
        text_color: 1, 1, 1, 1
        md_bg_color: 0.2, 0.6, 0.8, 1
    
    MDIconButton:
        icon: "delete"
        size_hint_x: 0.1
        theme_text_color: 'Error'
        on_release: root.delete_expense()

<AddExpenseDialogContent>:
    orientation: 'vertical'
    spacing: "15dp"
    size_hint_y: None
    height: "350dp"
    padding: "20dp"
    
    MDLabel:
        text: "Добавить расход"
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
            id: date_field
            hint_text: "Дата (дд.мм.гггг)"
            text: root.current_date
            size_hint_x: 0.6
        
        MDIconButton:
            icon: "calendar"
            size_hint_x: 0.1
            on_release: root.show_date_picker()
    
    MDTextField:
        id: name_field
        hint_text: "Наименование покупки"
        size_hint_y: None
        height: "60dp"
    
    MDBoxLayout:
        orientation: 'horizontal'
        size_hint_y: None
        height: "60dp"
        spacing: "10dp"
        
        MDTextField:
            id: amount_field
            hint_text: "Сумма"
            input_filter: 'float'
            size_hint_x: 0.7
        
        MDBoxLayout:
            orientation: 'horizontal'
            size_hint_x: 0.3
            spacing: "5dp"
            
            MDLabel:
                text: "Компенсация"
                size_hint_x: 0.7
                halign: 'center'
            
            MDCheckbox:
                id: compensation_check
                size_hint_x: 0.3
                active: False
    
    MDBoxLayout:
        orientation: 'horizontal'
        size_hint_y: None
        height: "50dp"
        spacing: "10dp"
        
        MDFlatButton:
            text: "ОТМЕНА"
            on_release: root.cancel_dialog()
            
        MDRaisedButton:
            text: "СОХРАНИТЬ"
            on_release: root.save_expense()
""")

class ExpenseCard(MDCard):
    expense_name = StringProperty("")
    expense_date = StringProperty("")
    expense_amount = StringProperty("")
    is_compensated = BooleanProperty(False)
    
    def __init__(self, expense_id, name, date, amount, compensated, screen_instance, **kwargs):
        super().__init__(**kwargs)
        self.expense_id = expense_id
        self.expense_name = name
        self.expense_date = date
        self.expense_amount = f"{amount:.2f} руб"
        self.is_compensated = compensated
        self.screen_instance = screen_instance  # Сохраняем ссылку на экран
        self.amount = amount
        self.current_compensated = compensated  # Текущее состояние компенсации
    
    def toggle_compensation(self, status):
        """Переключение статуса компенсации - только меняем состояние"""
        self.current_compensated = status
    
    def save_changes(self):
        """Сохранить изменения компенсации"""
        if self.is_compensated != self.current_compensated:
            # Обновляем в базе данных только если состояние изменилось
            db.toggle_expense_compensation(self.expense_id)
            self.is_compensated = self.current_compensated
        
        # Перезагружаем список для обновления сумм
        self.screen_instance.load_expenses()
        
        # Показываем сообщение об успешном сохранении
        success_dialog = MDDialog(
            title="Успех",
            text="Изменения сохранены!",
            buttons=[
                MDRaisedButton(
                    text="ОК",
                    on_release=lambda x: success_dialog.dismiss()
                ),
            ],
        )
        success_dialog.open()
    
    def delete_expense(self):
        """Удаление расхода с подтверждением"""
        confirm_dialog = MDDialog(
            title="Удаление расхода",
            text=f"Вы уверены, что хотите удалить расход '{self.expense_name}'?",
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    on_release=lambda x: confirm_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="УДАЛИТЬ",
                    theme_text_color="Custom",
                    text_color=(1, 1, 1, 1),
                    md_bg_color=(1, 0, 0, 1),
                    on_release=lambda x: self.confirm_delete(confirm_dialog)
                ),
            ],
        )
        confirm_dialog.open()
    
    def confirm_delete(self, dialog):
        """Подтверждение удаления"""
        db.delete_expense(self.expense_id)
        dialog.dismiss()
        self.screen_instance.load_expenses()

class AddExpenseDialogContent(BoxLayout):
    current_date = StringProperty("")
    
    def __init__(self, parent_screen, **kwargs):
        super().__init__(**kwargs)
        self.parent_screen = parent_screen
        self.current_date = datetime.now().strftime("%d.%m.%Y")
    
    def show_date_picker(self):
        # Здесь можно добавить календарь для выбора даты
        pass
    
    def cancel_dialog(self):
        if hasattr(self, 'dialog'):
            self.dialog.dismiss()
    
    def save_expense(self):
        date_text = self.ids.date_field.text.strip()
        name = self.ids.name_field.text.strip()
        amount_text = self.ids.amount_field.text.strip()
        is_compensated = self.ids.compensation_check.active
        
        # Валидация данных
        if not date_text:
            self.show_error("Введите дату")
            return
        
        if not name:
            self.show_error("Введите наименование покупки")
            return
        
        try:
            amount = float(amount_text)
            if amount <= 0:
                self.show_error("Сумма должна быть больше 0")
                return
        except ValueError:
            self.show_error("Введите корректную сумму")
            return
        
        try:
            # Парсим дату
            date_obj = datetime.strptime(date_text, "%d.%m.%Y")
            date_str = date_obj.strftime("%Y-%m-%d")
        except ValueError:
            self.show_error("Введите дату в формате дд.мм.гггг")
            return
        
        # Сохраняем в базу данных
        db.add_expense(date_str, name, amount, is_compensated)
        
        # Закрываем диалог
        if hasattr(self, 'dialog'):
            self.dialog.dismiss()
        
        # Обновляем список
        self.parent_screen.load_expenses()
    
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

class ExpensesScreen(Screen):
    total_amount = NumericProperty(0)
    compensated_amount = NumericProperty(0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.add_dialog = None
        self.expenses_data = []
    
    def on_enter(self):
        self.load_expenses()
    
    def go_back(self):
        self.manager.current = 'main'
    
    def load_expenses(self):
        # Очищаем старый список
        expenses_list = self.ids.expenses_list
        expenses_list.clear_widgets()
        
        # Получаем данные из базы
        self.expenses_data = db.get_all_expenses()
        
        # Создаем карточки для каждого расхода
        for expense in self.expenses_data:
            # Форматируем дату
            date_obj = datetime.strptime(expense['date'], "%Y-%m-%d")
            formatted_date = date_obj.strftime("%d.%m.%Y")
            
            # Создаем карточку
            card = ExpenseCard(
                expense_id=expense['id'],
                name=expense['name'],
                date=formatted_date,
                amount=expense['amount'],
                compensated=bool(expense['is_compensated']),
                screen_instance=self  # Передаем ссылку на текущий экран
            )
            
            expenses_list.add_widget(card)
        
        # Обновляем суммы
        self.calculate_totals()
    
    def calculate_totals(self):
        # Сумма расходов БЕЗ компенсации (те, что НЕ отмечены галочкой)
        total_without_compensation = sum(
            expense['amount'] for expense in self.expenses_data 
            if not expense['is_compensated']
        )
        
        # Сумма расходов С компенсацией (те, что отмечены галочкой)
        total_compensated = sum(
            expense['amount'] for expense in self.expenses_data 
            if expense['is_compensated']
        )
        
        # Теперь:
        # total_amount - это сумма расходов БЕЗ учета компенсированных
        # compensated_amount - это сумма компенсированных расходов
        self.total_amount = total_without_compensation
        self.compensated_amount = total_compensated
    
    def show_add_expense_dialog(self):
        content = AddExpenseDialogContent(self)
        self.add_dialog = MDDialog(
            title="Новый расход",
            type="custom",
            content_cls=content,
            size_hint=(0.8, 0.8)
        )
        content.dialog = self.add_dialog
        self.add_dialog.open()