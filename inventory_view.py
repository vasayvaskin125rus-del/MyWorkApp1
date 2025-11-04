from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.datatables import MDDataTable
from kivy.metrics import dp
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.menu import MDDropdownMenu
from kivymd.toast import toast

from database import db

Builder.load_string("""
<InventoryScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        
        MDTopAppBar:
            title: "Учет материалов склада"
            elevation: 4
            left_action_items: [['arrow-left', lambda x: root.go_back()]]
            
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
                        text: "Добавить материал"
                        on_release: root.show_add_dialog()
                    
                    MDRaisedButton:
                        text: "Обновить"
                        on_release: root.load_data()
                
                MDBoxLayout:
                    id: table_container
                    orientation: 'vertical'
                    size_hint_y: None
                    height: "500dp"
""")


class InventoryScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None
        self.data_table = None
        self.load_data()
    
    def load_data(self):
        """Загрузка данных склада"""
        # Очищаем контейнер таблицы
        table_container = self.ids.table_container
        table_container.clear_widgets()
        
        # Получаем данные из БД
        inventory = db.get_inventory_items()  # Используем новый метод
        
        # Создаем таблицу
        self.data_table = MDDataTable(
            size_hint=(1, 1),
            use_pagination=True,
            rows_num=10,
            column_data=[
                ("ID", dp(30)),
                ("Название", dp(100)),
                ("Количество", dp(80)),
                ("Ед. изм.", dp(60)),
                ("Действия", dp(100)),
            ],
            row_data=[],
        )
        
        # Заполняем таблицу данными
        for item in inventory:
            # Используем доступ к данным через ключи словаря
            row = [
                str(item['id']),
                item['name'],
                str(item['quantity']),
                item['unit'],
                "✏️ ❌"
            ]
            self.data_table.row_data.append(row)
        
        # Добавляем обработчик кликов
        self.data_table.bind(on_row_press=self.on_row_press)
        
        table_container.add_widget(self.data_table)
    
    def on_row_press(self, instance_table, instance_row):
        """Обработка клика по строке таблицы"""
        # Получаем индекс строки
        row_index = instance_row.index // len(instance_table.column_data)
        row_data = instance_table.row_data[row_index]
        
        # Получаем ID материала
        material_id = int(row_data[0])
        
        # Определяем, какая кнопка нажата (последняя колонка)
        col_index = instance_row.index % len(instance_table.column_data)
        
        if col_index == 4:  # Колонка "Действия"
            # Определяем позицию клика внутри ячейки
            cell_width = instance_table.width / len(instance_table.column_data)
            click_x = instance_row.x % cell_width
            
            if click_x < cell_width / 2:
                # Клик на редактирование (левая часть)
                self.edit_material(material_id)
            else:
                # Клик на удаление (правая часть)
                self.delete_material(material_id)
    
    def edit_material(self, material_id):
        """Редактирование материала"""
        # Находим материал в БД
        inventory = db.get_inventory_items()
        material = next((item for item in inventory if item['id'] == material_id), None)
        
        if not material:
            toast("Материал не найден")
            return
        
        # Создаем диалог редактирования
        content = MDBoxLayout(
            orientation="vertical",
            spacing="15dp",
            size_hint_y=None,
            height="250dp"
        )
        
        name_field = MDTextField(
            hint_text="Название материала",
            text=material['name'],
            size_hint_x=None,
            width="300dp"
        )
        
        quantity_field = MDTextField(
            hint_text="Количество",
            text=str(material['quantity']),
            size_hint_x=None,
            width="300dp"
        )
        
        unit_field = MDTextField(
            hint_text="Единица измерения",
            text=material['unit'],
            size_hint_x=None,
            width="300dp"
        )
        
        content.add_widget(name_field)
        content.add_widget(quantity_field)
        content.add_widget(unit_field)
        
        self.dialog = MDDialog(
            title="Редактировать материал",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDFlatButton(
                    text="Сохранить",
                    on_release=lambda x: self.save_material_changes(
                        material_id, name_field.text, quantity_field.text, unit_field.text
                    )
                ),
            ],
        )
        self.dialog.open()
    
    def save_material_changes(self, material_id, name, quantity, unit):
        """Сохранение изменений материала"""
        try:
            # Валидация данных
            if not name.strip():
                toast("Введите название материала")
                return
            
            try:
                quantity_val = float(quantity)
                if quantity_val < 0:
                    toast("Количество не может быть отрицательным")
                    return
            except ValueError:
                toast("Введите корректное количество")
                return
            
            if not unit.strip():
                toast("Введите единицу измерения")
                return
            
            # Обновляем данные в БД
            # Сначала получаем текущий материал
            inventory = db.get_inventory_items()
            current_material = next((item for item in inventory if item['id'] == material_id), None)
            
            if current_material:
                # Обновляем количество через новый метод
                success = db.update_inventory_quantity(name, quantity_val)
                if success:
                    toast("Материал обновлен")
                    self.dialog.dismiss()
                    self.load_data()
                else:
                    toast("Ошибка при обновлении")
            else:
                toast("Материал не найден")
                
        except Exception as e:
            toast(f"Ошибка: {str(e)}")
    
    def delete_material(self, material_id):
        """Удаление материала"""
        def confirm_delete(instance):
            success = db.delete_inventory_item(material_id)
            if success:
                toast("Материал удален")
                self.load_data()
            else:
                toast("Ошибка при удалении")
            self.dialog.dismiss()
        
        self.dialog = MDDialog(
            title="Подтверждение удаления",
            text="Вы уверены, что хотите удалить этот материал?",
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDFlatButton(
                    text="Удалить",
                    on_release=confirm_delete
                ),
            ],
        )
        self.dialog.open()
    
    def show_add_dialog(self):
        """Показать диалог добавления материала"""
        content = MDBoxLayout(
            orientation="vertical",
            spacing="15dp",
            size_hint_y=None,
            height="250dp"
        )
        
        name_field = MDTextField(
            hint_text="Название материала",
            size_hint_x=None,
            width="300dp"
        )
        
        quantity_field = MDTextField(
            hint_text="Количество",
            text="0",
            size_hint_x=None,
            width="300dp"
        )
        
        unit_field = MDTextField(
            hint_text="Единица измерения",
            text="шт",
            size_hint_x=None,
            width="300dp"
        )
        
        content.add_widget(name_field)
        content.add_widget(quantity_field)
        content.add_widget(unit_field)
        
        self.dialog = MDDialog(
            title="Добавить материал",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="Отмена",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDFlatButton(
                    text="Добавить",
                    on_release=lambda x: self.add_material(
                        name_field.text, quantity_field.text, unit_field.text
                    )
                ),
            ],
        )
        self.dialog.open()
    
    def add_material(self, name, quantity, unit):
        """Добавление нового материала"""
        try:
            # Валидация данных
            if not name.strip():
                toast("Введите название материала")
                return
            
            try:
                quantity_val = float(quantity)
                if quantity_val < 0:
                    toast("Количество не может быть отрицательным")
                    return
            except ValueError:
                toast("Введите корректное количество")
                return
            
            if not unit.strip():
                toast("Введите единицу измерения")
                return
            
            # Добавляем в БД
            success = db.add_inventory_item(name, quantity_val, unit)
            if success:
                toast("Материал добавлен")
                self.dialog.dismiss()
                self.load_data()
            else:
                toast("Ошибка при добавлении материала")
                
        except Exception as e:
            toast(f"Ошибка: {str(e)}")
    
    def go_back(self):
        """Возврат на главный экран"""
        self.manager.current = 'main'