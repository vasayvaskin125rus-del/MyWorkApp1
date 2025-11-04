from kivy.lang import Builder
from kivy.uix.screenmanager import Screen
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.textfield import MDTextField
from kivymd.uix.card import MDCard
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.label import MDLabel
from kivymd.uix.list import MDList, OneLineListItem
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp
from database import db

Builder.load_string("""
<WorkTypesScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        spacing: '10dp'
        padding: '10dp'
        
        MDTopAppBar:
            title: "Виды работ"
            elevation: 10
            left_action_items: [['arrow-left', lambda x: root.go_back()]]
            right_action_items: [['database-import', lambda x: root.import_base_work_types()], ['plus', lambda x: root.show_add_dialog()]]
        
        MDBoxLayout:
            orientation: 'vertical'
            spacing: '10dp'
            size_hint_y: None
            height: self.minimum_height
            
            MDLabel:
                text: "Справочник видов работ"
                theme_text_color: "Primary"
                font_style: "H6"
                size_hint_y: None
                height: self.texture_size[1] + dp(10)
            
            MDBoxLayout:
                orientation: 'horizontal'
                spacing: '10dp'
                size_hint_y: None
                height: dp(40)
                
                MDTextField:
                    id: search_field
                    hint_text: "Поиск по названию..."
                    mode: "round"
                    size_hint_x: 0.7
                    on_text: root.search_work_types(self.text)
                
                MDIconButton:
                    icon: "filter"
                    theme_text_color: "Primary"
                    on_release: root.show_filter_menu()
        
        ScrollView:
            do_scroll_x: False
            do_scroll_y: True
            
            MDList:
                id: work_types_list
                spacing: '10dp'
                padding: '5dp'

<WorkTypeCard>:
    orientation: 'vertical'
    size_hint_y: None
    height: dp(120)
    padding: '10dp'
    spacing: '5dp'
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: '10dp'
        
        MDBoxLayout:
            orientation: 'vertical'
            spacing: '2dp'
            size_hint_x: 0.7
            
            MDLabel:
                id: name_label
                theme_text_color: "Primary"
                font_style: "Subtitle1"
                size_hint_y: None
                height: self.texture_size[1]
                shorten: True
                shorten_from: 'right'
                text_size: self.width, None
            
            MDBoxLayout:
                orientation: 'horizontal'
                spacing: '10dp'
                size_hint_y: None
                height: dp(20)
                
                MDLabel:
                    id: price_label
                    theme_text_color: "Secondary"
                    font_style: "Caption"
                    size_hint_x: 0.5
                
                MDLabel:
                    id: unit_label
                    theme_text_color: "Secondary"
                    font_style: "Caption"
                    size_hint_x: 0.3
        
        MDBoxLayout:
            orientation: 'vertical'
            spacing: '5dp'
            size_hint_x: 0.3
            
            MDRaisedButton:
                text: "РЕДАКТ."
                size_hint_x: 1
                size_hint_y: None
                height: dp(30)
                font_size: '10sp'
                on_release: root.edit_work_type()
            
            MDRaisedButton:
                text: "УДАЛИТЬ"
                size_hint_x: 1
                size_hint_y: None
                height: dp(30)
                font_size: '10sp'
                md_bg_color: 1, 0.4, 0.4, 1
                on_release: root.delete_work_type()

<AddWorkTypeContent>:
    orientation: 'vertical'
    spacing: '15dp'
    size_hint_y: None
    height: dp(250)
    padding: '10dp'
    
    MDTextField:
        id: name_field
        hint_text: "Название работы"
        mode: "rectangle"
        size_hint_y: None
        height: dp(50)
    
    MDBoxLayout:
        orientation: 'horizontal'
        spacing: '10dp'
        size_hint_y: None
        height: dp(50)
        
        MDTextField:
            id: price_field
            hint_text: "Цена"
            mode: "rectangle"
            size_hint_x: 0.6
            input_filter: 'float'
            
        MDTextField:
            id: unit_field
            hint_text: "Ед. изм."
            mode: "rectangle"
            size_hint_x: 0.4
            text: "шт"
    
    MDLabel:
        text: "Популярные единицы измерения: шт, м, м.кв"
        theme_text_color: "Secondary"
        font_style: "Caption"
        size_hint_y: None
        height: dp(20)
""")

class WorkTypeCard(MDCard):
    """Карточка вида работ"""
    def __init__(self, work_type_data, screen_instance, **kwargs):
        super().__init__(**kwargs)
        self.work_type_id = work_type_data['id']
        self.work_type_name = work_type_data['name']
        self.work_type_price = work_type_data['price']
        self.work_type_unit = work_type_data['unit']
        self.screen_instance = screen_instance
        
        # Устанавливаем текст в виджеты после их создания
        self.ids.name_label.text = self.work_type_name
        self.ids.price_label.text = f"Цена: {self.work_type_price:.2f} руб"
        self.ids.unit_label.text = f"Ед.: {self.work_type_unit}"
        
        self.elevation = 2
        self.padding = dp(10)
    
    def edit_work_type(self):
        """Редактирование вида работ"""
        self.screen_instance.edit_work_type(self.work_type_id)
    
    def delete_work_type(self):
        """Удаление вида работ"""
        self.screen_instance.confirm_delete_work_type(self.work_type_id)

class AddWorkTypeContent(MDBoxLayout):
    """Содержимое диалога добавления/редактирования"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

class WorkTypesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.dialog = None
        self.delete_confirm_dialog = None
        self.item_to_delete = None
        self.filter_menu = None
        self.current_filter = "all"
        self.load_data()
    
    def go_back(self):
        self.manager.current = 'main'
    
    def on_enter(self):
        self.load_data()
    
    def load_data(self, filter_type="all", search_text=""):
        """Загрузка данных с фильтрацией и поиском"""
        work_types_list = self.ids.work_types_list
        work_types_list.clear_widgets()
        
        # Получаем и фильтруем данные
        work_types = db.get_work_types()
        
        # Применяем поиск
        if search_text:
            work_types = [wt for wt in work_types if search_text.lower() in wt['name'].lower()]
        
        # Применяем фильтр по единицам измерения
        if filter_type != "all":
            work_types = [wt for wt in work_types if wt['unit'] == filter_type]
        
        # Сортируем по названию
        work_types_sorted = sorted(work_types, key=lambda x: x['name'].lower())
        
        # Добавляем карточки
        for work_type in work_types_sorted:
            card = WorkTypeCard(work_type, self)
            work_types_list.add_widget(card)
        
        # Показываем сообщение если нет данных
        if not work_types_sorted:
            no_data_card = MDCard(
                orientation='vertical',
                padding=dp(20),
                size_hint_y=None,
                height=dp(80),
                elevation=2
            )
            no_data_label = MDLabel(
                text="Нет данных для отображения",
                halign='center',
                theme_text_color="Secondary"
            )
            no_data_card.add_widget(no_data_label)
            work_types_list.add_widget(no_data_card)
    
    def search_work_types(self, search_text):
        """Поиск видов работ"""
        self.load_data(self.current_filter, search_text)
    
    def show_filter_menu(self):
        """Показать меню фильтрации"""
        menu_items = [
            {
                "text": "Все единицы",
                "viewclass": "OneLineListItem",
                "on_release": lambda x="all": self.apply_filter(x),
            },
            {
                "text": "шт",
                "viewclass": "OneLineListItem", 
                "on_release": lambda x="шт": self.apply_filter(x),
            },
            {
                "text": "м",
                "viewclass": "OneLineListItem",
                "on_release": lambda x="м": self.apply_filter(x),
            },
            {
                "text": "м.кв", 
                "viewclass": "OneLineListItem",
                "on_release": lambda x="м.кв": self.apply_filter(x),
            }
        ]
        
        self.filter_menu = MDDropdownMenu(
            caller=self.ids.search_field,
            items=menu_items,
            width_mult=4
        )
        self.filter_menu.open()
    
    def apply_filter(self, filter_type):
        """Применить фильтр"""
        self.current_filter = filter_type
        if self.filter_menu:
            self.filter_menu.dismiss()
        self.load_data(filter_type, self.ids.search_field.text)
    
    def show_add_dialog(self):
        """Показать диалог добавления"""
        self.dialog = MDDialog(
            title="Добавить вид работ",
            type="custom",
            content_cls=AddWorkTypeContent(),
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    theme_text_color="Primary",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDRaisedButton(
                    text="СОХРАНИТЬ", 
                    on_release=lambda x: self.save_work_type()
                ),
            ],
            size_hint=(0.8, None),
            height=dp(400)
        )
        self.dialog.open()
    
    def save_work_type(self):
        """Сохранить новый вид работ"""
        content = self.dialog.content_cls
        name = content.ids.name_field.text.strip()
        price_text = content.ids.price_field.text.strip()
        unit = content.ids.unit_field.text.strip()
        
        if not name:
            self.show_error_dialog("Введите название работы")
            return
        
        if not price_text:
            self.show_error_dialog("Введите цену")
            return
            
        if not unit:
            self.show_error_dialog("Введите единицу измерения")
            return
        
        try:
            price = float(price_text)
            if price < 0:
                self.show_error_dialog("Цена не может быть отрицательной")
                return
        except ValueError:
            self.show_error_dialog("Цена должна быть числом")
            return
        
        # Используем новый метод базы данных
        success = db.create_work_type(name, price, unit)
        if success:
            self.dialog.dismiss()
            self.load_data()
        else:
            self.show_error_dialog("Ошибка сохранения. Возможно, такой вид работ уже существует.")
    
    def edit_work_type(self, work_type_id):
        """Редактировать вид работ"""
        work_type = db.get_work_type_by_id(work_type_id)
        if not work_type:
            self.show_error_dialog("Вид работ не найден")
            return
        
        self.dialog = MDDialog(
            title="Редактировать вид работ",
            type="custom", 
            content_cls=AddWorkTypeContent(),
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    theme_text_color="Primary",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDRaisedButton(
                    text="СОХРАНИТЬ",
                    on_release=lambda x: self.update_work_type(work_type_id)
                ),
            ],
            size_hint=(0.8, None),
            height=dp(400)
        )
        
        # Заполняем поля данными
        content = self.dialog.content_cls
        content.ids.name_field.text = work_type['name']
        content.ids.price_field.text = str(work_type['price'])
        content.ids.unit_field.text = work_type['unit']
        
        self.dialog.open()
    
    def update_work_type(self, work_type_id):
        """Обновить вид работ"""
        content = self.dialog.content_cls
        name = content.ids.name_field.text.strip()
        price_text = content.ids.price_field.text.strip()
        unit = content.ids.unit_field.text.strip()
        
        if not name:
            self.show_error_dialog("Введите название работы")
            return
        
        if not price_text:
            self.show_error_dialog("Введите цену")
            return
            
        if not unit:
            self.show_error_dialog("Введите единицу измерения")
            return
        
        try:
            price = float(price_text)
            if price < 0:
                self.show_error_dialog("Цена не может быть отрицательной")
                return
        except ValueError:
            self.show_error_dialog("Цена должна быть числом")
            return
        
        # Используем новый метод базы данных
        success = db.update_work_type(work_type_id, name, price, unit)
        if success:
            self.dialog.dismiss()
            self.load_data()
        else:
            self.show_error_dialog("Ошибка обновления. Возможно, такое название уже существует.")
    
    def confirm_delete_work_type(self, work_type_id):
        """Подтверждение удаления"""
        work_type = db.get_work_type_by_id(work_type_id)
        if not work_type:
            return
        
        self.item_to_delete = work_type_id
        
        self.delete_confirm_dialog = MDDialog(
            title="Подтверждение удаления",
            text=f"Вы действительно хотите удалить вид работ:\n\"{work_type['name']}\"?\n\nЭто действие нельзя отменить!",
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    theme_text_color="Primary",
                    on_release=lambda x: self.delete_confirm_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="УДАЛИТЬ",
                    md_bg_color=(1, 0.4, 0.4, 1),
                    on_release=lambda x: self.delete_work_type()
                ),
            ],
            size_hint=(0.8, None)
        )
        self.delete_confirm_dialog.open()
    
    def delete_work_type(self):
        """Удалить вид работ"""
        if self.item_to_delete:
            success = db.delete_work_type(self.item_to_delete)
            
            if self.delete_confirm_dialog:
                self.delete_confirm_dialog.dismiss()
            
            if success:
                self.load_data()
            else:
                self.show_error_dialog("Не удалось удалить вид работ. Возможно, он используется в других записях.")
    
    def show_error_dialog(self, message):
        """Показать диалог ошибки"""
        error_dialog = MDDialog(
            title="Ошибка",
            text=message,
            buttons=[
                MDRaisedButton(
                    text="OK",
                    on_release=lambda x: error_dialog.dismiss()
                ),
            ],
            size_hint=(0.8, None)
        )
        error_dialog.open()
    
    def import_base_work_types(self):
        """Очистка и импорт только оригинальных видов работ"""
        self.confirm_dialog = MDDialog(
            title="Очистка базы",
            text="Это действие удалит ВСЕ текущие виды работ и загрузит оригинальную базу. Продолжить?",
            buttons=[
                MDFlatButton(
                    text="ОТМЕНА",
                    theme_text_color="Primary", 
                    on_release=lambda x: self.confirm_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="ПРОДОЛЖИТЬ",
                    on_release=self.clear_and_import
                ),
            ],
            size_hint=(0.8, None)
        )
        self.confirm_dialog.open()
    
    def clear_and_import(self, *args):
        """Очищает базу и импортирует оригинальные данные"""
        try:
            # Очищаем таблицу видов работ
            db.execute_query("DELETE FROM work_types")
            
            # Импортируем только оригинальные данные
            base_work_types = [
                {"name": "актуализация 1 волокна в муфте", "price": 3.58, "unit": "шт"},
                {"name": "актуализация 1 порта на кроссе (на узле связи)", "price": 6.27, "unit": "шт"},
                {"name": "диагностика ВОК (1шт- 1\\2 часа)", "price": 107.4, "unit": "шт"},
                {"name": "закапывание траншеи", "price": 107.4, "unit": "м"},
                {"name": "замазка тех.отверстий", "price": 17.9, "unit": "шт"},
                {"name": "затягивание кабеля\\жгута в гофру", "price": 3.58, "unit": "м"},
                {"name": "затягивание кабеля\\жгута в металогофру", "price": 4.3, "unit": "м"},
                {"name": "зачистка бронированного ВОК", "price": 179, "unit": "шт"},
                {"name": "зачистка самонесущего ВОК", "price": 107.4, "unit": "шт"},
                {"name": "зачистка троссированного\\FTTH ВОК", "price": 53.7, "unit": "шт"},
                {"name": "жгутование кабеля", "price": 0.5, "unit": "шт"},
                {"name": "кроссировка", "price": 6.45, "unit": "шт"},
                {"name": "крепление муфты на стене\\опоре (без использования лестницы)", "price": 17.9, "unit": "шт"},
                {"name": "крепление муфты на стене\\опоре (с использования лестницы)", "price": 71.6, "unit": "шт"},
                {"name": "крепление устройства запаса кабеля на опоре", "price": 53.7, "unit": "шт"},
                {"name": "монтаж АКБ", "price": 107.4, "unit": "шт"},
                {"name": "монтаж ИБП\\УБП", "price": 107.4, "unit": "шт"},
                {"name": "монтаж запаса кабеля (с креплением на стене\\опоре)", "price": 2.51, "unit": "м"},
                {"name": "монтаж запаса кабеля\\жгута (без крепления)", "price": 0.72, "unit": "м"},
                {"name": "монтаж камеры\\роутера\\точек доступа\\кросс бокса на стену", "price": 71.6, "unit": "шт"},
                {"name": "монтаж модульного оборудования", "price": 10.74, "unit": "шт"},
                {"name": "монтаж стоечного оборудования", "price": 64.44, "unit": "шт"},
                {"name": "монтаж замка", "price": 134.25, "unit": "шт"},
                {"name": "настройка стандартоного активного оборудования", "price": 35.8, "unit": "шт"},
                {"name": "настройка специализированного активного оборудования", "price": 143.2, "unit": "шт"},
                {"name": "натягивание стальки", "price": 3.94, "unit": "шт"},
                {"name": "переезд", "price": 142, "unit": "шт"},
                {"name": "подвес ВОК самонес\\трос либо UTP трос", "price": 11.03, "unit": "м"},
                {"name": "подключ. Тел.шкафа к электропитанию (в СЩ)", "price": 179, "unit": "шт"},
                {"name": "подключ. Тел.шкафа к электропитанию (к ВРУ)", "price": 322.2, "unit": "шт"},
                {"name": "подкл.заземления", "price": 53.7, "unit": "шт"},
                {"name": "подготовка коммутатора", "price": 21.48, "unit": "шт"},
                {"name": "подтяжка пролета", "price": 107.4, "unit": "шт"},
                {"name": "поиск пар в многопарном кабеле\\жгуте", "price": 53.7, "unit": "шт"},
                {"name": "прокаладка ВОК самонес по куммуникациям", "price": 10.74, "unit": "м"},
                {"name": "прокаладка ВОК самонес по стене (готовой трассе)", "price": 17.19, "unit": "м"},
                {"name": "прокаладка ВОК\\UTP трос по куммуникациям", "price": 7.99, "unit": "м"},
                {"name": "прокаладка ВОК\\UTP трос по стене (готовой трассе)", "price": 15.4, "unit": "м"},
                {"name": "прокладка UTP 25x2\\RG-11\\ВВГ 3х2,5\\гофрированной трубы\\жгута по коммуникациям", "price": 7.88, "unit": "м"},
                {"name": "прокладка UTP 25х2\\гофры\\ ВОК\\UTP трос\\жгута по стене (JST)", "price": 15.04, "unit": "м"},
                {"name": "прокладка UTP 25х2\\гофры\\ ВОК\\UTP трос\\жгута по стене (по готовой трассе)", "price": 7.88, "unit": "м"},
                {"name": "Прокладка UTP\\RG-6\\ВВГ 3Х1,5\\ПВЗ 1Х4\\ВОК FTTX по куммуникациям", "price": 6.45, "unit": "м"},
                {"name": "Прокладка UTP\\RG-6\\ВОК FTTX по стене (JST,гвозди)", "price": 14.32, "unit": "м"},
                {"name": "Прокладка UTP\\RG-6\\ВОК FTTX по стене (по готовой трассе)", "price": 3.94, "unit": "м"},
                {"name": "прокладка ВОК броня\\гофры\\металогофры с кабелями по стене\\опоре (скобы\\лента)", "price": 28.64, "unit": "м"},
                {"name": "прокладка ВОК в канализации", "price": 14.5, "unit": "м"},
                {"name": "прокладка ВОК\\гофриры с кабелями в грунт", "price": 8.59, "unit": "м"},
                {"name": "прокладка гофры по стене (с креплением скобами)", "price": 26.85, "unit": "м"},
                {"name": "прокладка кабеля\\жгута\\гофры без крепления", "price": 0.72, "unit": "м"},
                {"name": "прочие работы (1шт-1\\2 часа  )", "price": 107.4, "unit": "шт"},
                {"name": "проверка предоставления услуг связи", "price": 35.8, "unit": "шт"},
                {"name": "разборка муфты\\кросса (кроме кросс-бокса)", "price": 71.6, "unit": "шт"},
                {"name": "работа с  кросс-боксом (GPZD, GPZF, GPZH)", "price": 42.96, "unit": "шт"},
                {"name": "расшивка патч-панели (24 порта)", "price": 161.1, "unit": "шт"},
                {"name": "ремонт линий связи", "price": 125.3, "unit": "шт"},
                {"name": "рытье траншеи ручным способом (до 0,7м)", "price": 214.8, "unit": "м"},
                {"name": "сборка больш.эл.щитка", "price": 859.2, "unit": "шт"},
                {"name": "сборка малого эл.щитка", "price": 322.2, "unit": "шт"},
                {"name": "сборка муфты\\кросса (кроме кросс-бокса)", "price": 107.4, "unit": "шт"},
                {"name": "сборка\\разборка курамогранит", "price": 89.5, "unit": "м.кв"},
                {"name": "сборка\\расборка армстронг", "price": 26.85, "unit": "м.кв"},
                {"name": "сборка\\расборка сайдинг\\алюкобонд", "price": 125.3, "unit": "м.кв"},
                {"name": "сборка\\разборка реечный потолок", "price": 107.4, "unit": "м.кв"},
                {"name": "сварка волокна", "price": 17.9, "unit": "шт"},
                {"name": "сверление в декор перегородках", "price": 17.9, "unit": "шт"},
                {"name": "сверление в метал.конструкциях", "price": 107.4, "unit": "шт"},
                {"name": "сверление керамогранита", "price": 17.9, "unit": "шт"},
                {"name": "сверление межэтажки  d больше 35", "price": 125.3, "unit": "шт"},
                {"name": "сверление межэтажки  d меньше 35", "price": 89.5, "unit": "шт"},
                {"name": "сверление межэтажки Hilti", "price": 286.4, "unit": "шт"},
                {"name": "сверление т\\о до 20", "price": 53.7, "unit": "шт"},
                {"name": "сверление т\\о от 20 до 40", "price": 107.4, "unit": "шт"},
                {"name": "сверление т\\о от 40", "price": 161.1, "unit": "шт"},
                {"name": "соединение медного кабеля (RJ45, F RG-6)", "price": 10.74, "unit": "шт"},
                {"name": "соединение медного кабеля (фастконнектор, скотчлоки,розетка, RG-11)", "price": 17.9, "unit": "шт"},
                {"name": "установка АКБ", "price": 107.4, "unit": "шт"},
                {"name": "установка ИБП\\УБП", "price": 107.4, "unit": "шт"},
                {"name": "установка закладной трубы", "price": 17.9, "unit": "шт"},
                {"name": "установка кабель-канала <=40 мм", "price": 35.8, "unit": "шт"},
                {"name": "установка кабель-канала > 40 мм", "price": 42.96, "unit": "шт"},
                {"name": "установка пассивных элементов КТВ", "price": 14.32, "unit": "шт"},
                {"name": "установка п\\э трубы", "price": 44.75, "unit": "шт"},
                {"name": "установка распредкоробки", "price": 44.75, "unit": "шт"},
                {"name": "установка розетки RJ45", "price": 35.8, "unit": "шт"},
                {"name": "установка тел.ком шкафа (настен) LOFT", "price": 286.4, "unit": "шт"},
                {"name": "установка тел.ком шкафа (настен) ЩИТ", "price": 44.75, "unit": "шт"},
                {"name": "установка тел.ком шкафа\\стойки (напольного)", "price": 429.6, "unit": "шт"},
                {"name": "установка узла крепления \"трубостойка\"", "price": 429.6, "unit": "шт"},
                {"name": "установка узла крепления \"уголок\"", "price": 161.1, "unit": "шт"},
                {"name": "установка узла крепления \"ухо\"", "price": 107.4, "unit": "шт"},
                {"name": "установка узла крепления \"шпилька\"", "price": 161.1, "unit": "шт"},
                {"name": "установка узла крепления кабеля на опору", "price": 71.6, "unit": "шт"},
                {"name": "установка точки крепления", "price": 44.75, "unit": "шт"},
                {"name": "установка эл.автомата", "price": 71.6, "unit": "шт"},
                {"name": "установка эл.розетки", "price": 89.5, "unit": "шт"},
                {"name": "электрические измерения", "price": 17.9, "unit": "шт"},
                {"name": "юстировка камеры\\точки доступа", "price": 35.8, "unit": "шт"},
                {"name": "Хозработы", "price": 97.09, "unit": "шт"},
                {"name": "штрабление 1 м.(1 метр=3 прочих)", "price": 322.2, "unit": "шт"}
            ]
            
            result = db.import_work_types_bulk(base_work_types)
            
            if self.confirm_dialog:
                self.confirm_dialog.dismiss()
            
            self.show_import_result(result)
            self.load_data()
            
        except Exception as e:
            print(f"Ошибка очистки и импорта: {e}")
            if self.confirm_dialog:
                self.confirm_dialog.dismiss()
    
    def show_import_result(self, result):
        """Показать результат импорта"""
        self.dialog = MDDialog(
            title="База очищена и обновлена",
            text=f"Загружено: {result['imported']} видов работ\nОбновлено: {result['updated']}\nВсего в базе: {result['total']}",
            buttons=[
                MDRaisedButton(text="OK", on_release=lambda x: self.dialog.dismiss()),
            ],
            size_hint=(0.8, None)
        )
        self.dialog.open()