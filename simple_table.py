from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton

class SimpleTable(BoxLayout):
    def __init__(self, columns, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.columns = columns
        self.create_header()
        
        self.scroll = ScrollView()
        self.body = GridLayout(cols=len(columns), size_hint_y=None)
        self.body.bind(minimum_height=self.body.setter('height'))
        self.scroll.add_widget(self.body)
        self.add_widget(self.scroll)
    
    def create_header(self):
        header = GridLayout(cols=len(self.columns), size_hint_y=None, height=40)
        for col in self.columns:
            header.add_widget(MDLabel(text=col, bold=True, halign='center'))
        self.add_widget(header)
    
    def add_row(self, data, on_edit=None, on_delete=None, edit_text="РЕДАКТИРОВАТЬ", delete_text="УДАЛИТЬ", extra_buttons=None):
        for i, item in enumerate(data):
            cell = MDLabel(text=str(item), halign='center', size_hint_y=None, height=40)
            self.body.add_widget(cell)
        
        # Добавляем кнопки действий
        actions_box = BoxLayout(size_hint_y=None, height=40, spacing=5)
        
        if on_edit:
            edit_btn = MDRaisedButton(text=edit_text, size_hint_x=None, width=100)
            edit_btn.bind(on_release=lambda x, id=data[0]: on_edit(id))
            actions_box.add_widget(edit_btn)
        
        if on_delete:
            delete_btn = MDRaisedButton(text=delete_text, size_hint_x=None, width=100)
            delete_btn.bind(on_release=lambda x, id=data[0]: on_delete(id))
            actions_box.add_widget(delete_btn)
        
        # Добавляем дополнительные кнопки
        if extra_buttons:
            for button_config in extra_buttons:
                extra_btn = MDRaisedButton(
                    text=button_config["text"], 
                    size_hint_x=None, 
                    width=100
                )
                extra_btn.bind(on_release=lambda x, id=data[0], callback=button_config["callback"]: callback(id))
                actions_box.add_widget(extra_btn)
        
        self.body.add_widget(actions_box)
    
    def clear_rows(self):
        self.body.clear_widgets()