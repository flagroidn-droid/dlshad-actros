import sqlite3
from datetime import datetime
from kivy.app import App
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.metrics import dp

DTC = {
    "P0100": "کێشە لە بازنەی سنسەری MAF.",
    "P0101": "خوێندنەوەی MAF نائاساییە؛ فلتەری هەوا، لیک و سنسەر بپشکنە.",
    "P0110": "کێشە لە سنسەری پلەی گەرمی هەوای چوونەژوورەوە.",
    "P0299": "فشاری بووستی توربۆ کەمە؛ بۆری هەوا، ئینتەرکولەر و لیک بپشکنە.",
    "P0300": "سووتانی ناتەواو یان نائاسایی لە سیلەندەرەکان.",
    "P0401": "جریانی EGR کەمە؛ ڤاڵڤ و ڕێڕەوی EGR بپشکنە.",
    "P0402": "جریانی EGR زیاترە لە ئاستی چاوەڕوانکراو.",
    "P0420": "کارایی کاتالیزەر لە سنووری چاوەڕوانکراو کەمترە.",
    "P0500": "کێشە لە سیگناڵی سنسەری خێرایی ئۆتۆمبێل.",
    "P0520": "کێشە لە بازنەی سنسەری فشاری ڕۆن.",
    "P0700": "TCM کێشەیەکی لە سیستەمی گێڕ تۆمار کردووە؛ کۆدی TCM بخوێنەوە.",
    "P0715": "کێشە لە سنسەری خێرایی چوونەژوورەوەی گێڕ.",
    "P0720": "کێشە لە سنسەری خێرایی دەرچوونی گێڕ.",
    "P0087": "فشاری سووتەمەنی کەمە؛ فلتەر، پەمپ و ڕێڕەو بپشکنە.",
    "P0088": "فشاری سووتەمەنی بەرزە؛ سیستەمی کۆنترۆڵ پشکنە.",
    "P2002": "کارایی DPF نائاساییە؛ دۆخی فلتەر و regeneration پشکنە.",
    "P2459": "دووبارەبوونەوەی پاککردنەوەی DPF زۆرە؛ هۆکاری بنەڕەتی پشکنە."
}

KV = """
<Screen>:
    canvas.before:
        Color:
            rgba: 0.035, 0.055, 0.085, 1
        Rectangle:
            pos: self.pos
            size: self.size

<NavButton@Button>:
    background_normal: ''
    background_down: ''
    background_color: (0.12, 0.36, 0.55, 1) if self.state == 'normal' else (0.08, 0.27, 0.42, 1)
    color: 1, 1, 1, 1
    font_size: '16sp'
    size_hint_y: None
    height: dp(54)

<Heading@Label>:
    color: 0.96, 0.72, 0.30, 1
    font_size: '24sp'
    bold: True
    size_hint_y: None
    height: dp(58)

<Home>:
    BoxLayout:
        orientation: 'vertical'
        padding: dp(20)
        spacing: dp(12)
        Heading:
            text: 'DLSHAD ACTROS'
            font_size: '29sp'
        Label:
            text: 'یاریدەدەری تەکنیکی Mercedes-Benz Actros'
            color: 0.9, 0.92, 0.95, 1
        Label:
            text: 'Actros 1846 MP2  •  2007'
            color: 0.96, 0.72, 0.30, 1
        Widget:
            size_hint_y: 0.25
        NavButton:
            text: 'تۆمارکردنی کێشە'
            on_release: app.go('diagnose')
        NavButton:
            text: 'گەڕان بەدوای کۆدی DTC'
            on_release: app.go('dtc')
        NavButton:
            text: 'مێژووی کێشەکان'
            on_release: app.open_history()
        NavButton:
            text: 'دەربارەی ئەپەکە'
            on_release: app.go('about')
        Widget:
            size_hint_y: 0.25
        Label:
            text: 'OFFLINE EDITION  •  Version 1.1.0'
            color: 0.55, 0.64, 0.74, 1
            font_size: '11sp'
            size_hint_y: None
            height: dp(24)

<Diagnose>:
    BoxLayout:
        orientation: 'vertical'
        padding: dp(16)
        spacing: dp(10)
        Heading:
            text: 'تۆمارکردنی کێشە'
        Label:
            text: 'نیشانەکان و زانیارییەکانی کێشەکە بنووسە.'
            color: 0.85, 0.88, 0.92, 1
            size_hint_y: None
            height: dp(40)
        TextInput:
            id: symptom
            hint_text: 'وەسفی کێشەکە...'
            multiline: True
            padding: dp(12)
            background_color: 0.10, 0.14, 0.20, 1
            foreground_color: 1, 1, 1, 1
            hint_text_color: 0.65, 0.70, 0.77, 1
        Label:
            id: result
            text: 'ئەم بەشە کێشەکە تۆمار دەکات؛ دیاریکردنی هۆکار پێویستی بە پشکنینی فنی هەیە.'
            color: 0.86, 0.89, 0.93, 1
            text_size: self.width, None
            halign: 'left'
            valign: 'middle'
            size_hint_y: 0.25
        NavButton:
            text: 'پاشەکەوتکردن'
            on_release: app.save_symptom(root.ids.symptom.text)
        NavButton:
            text: 'گەڕانەوە'
            on_release: app.go('home')

<DTCPage>:
    BoxLayout:
        orientation: 'vertical'
        padding: dp(16)
        spacing: dp(10)
        Heading:
            text: 'گەڕان بەدوای DTC'
        TextInput:
            id: code
            hint_text: 'کۆدی هەڵە، وەک P0401'
            multiline: False
            size_hint_y: None
            height: dp(54)
            padding: dp(12)
            background_color: 0.10, 0.14, 0.20, 1
            foreground_color: 1, 1, 1, 1
        NavButton:
            text: 'گەڕان'
            on_release: app.lookup_dtc(root.ids.code.text)
        Label:
            id: answer
            text: 'کۆدەکە بنووسە و گەڕان دابگرە.'
            color: 0.9, 0.92, 0.95, 1
            text_size: self.width, None
            halign: 'left'
            valign: 'top'
        Label:
            text: 'تێبینی: لیستەکە کۆدە گشتییەکانی OBD-II ـە؛ هەموو کۆدە تایبەتەکانی Actros ناگرێتەوە.'
            color: 0.96, 0.72, 0.30, 1
            text_size: self.width, None
            halign: 'left'
            valign: 'middle'
            size_hint_y: None
            height: dp(75)
        NavButton:
            text: 'گەڕانەوە'
            on_release: app.go('home')

<History>:
    BoxLayout:
        orientation: 'vertical'
        padding: dp(16)
        spacing: dp(10)
        Heading:
            text: 'مێژووی کێشەکان'
        ScrollView:
            do_scroll_x: False
            Label:
                id: records
                text: 'هێشتا هیچ کێشەیەک تۆمار نەکراوە.'
                color: 0.9, 0.92, 0.95, 1
                size_hint_y: None
                height: max(self.texture_size[1] + dp(30), dp(120))
                text_size: self.width - dp(20), None
                halign: 'left'
                valign: 'top'
        NavButton:
            text: 'سڕینەوەی هەموو مێژوو'
            background_color: 0.55, 0.16, 0.16, 1
            on_release: app.clear_history()
        NavButton:
            text: 'گەڕانەوە'
            on_release: app.go('home')

<About>:
    BoxLayout:
        orientation: 'vertical'
        padding: dp(18)
        spacing: dp(12)
        Heading:
            text: 'دەربارەی ئەپەکە'
        Label:
            text: 'ئەم وەشانە ئامرازێکی ئۆفلاینە بۆ تۆمارکردنی نیشانەکان و گەڕان لە چەند کۆدی گشتی OBD-II.\\n\\nهێشتا پەیوەندی بە ECU، ئامێری دیاگنۆستیک، Xentry یان AIی ئۆنلاین نییە.\\n\\nپێش گۆڕینی پارچە یان کارکردن لەسەر ترەمز، فشاری هەوا، سووتەمەنی و گێڕ، بە دیاگنۆستیکی گونجاو پشتڕاستی بکەرەوە.'
            color: 0.9, 0.92, 0.95, 1
            text_size: self.width, None
            halign: 'left'
            valign: 'top'
        NavButton:
            text: 'گەڕانەوە'
            on_release: app.go('home')
"""

class Home(Screen):
    pass

class Diagnose(Screen):
    pass

class DTCPage(Screen):
    pass

class History(Screen):
    pass

class About(Screen):
    pass


class DLSHADActrosApp(App):
    def build(self):
        self.title = "DLSHAD ACTROS"
        Window.clearcolor = (0.035, 0.055, 0.085, 1)
        self.db_path = self.user_data_dir + "/actros_history.db"
        with sqlite3.connect(self.db_path) as con:
            con.execute("""CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symptom TEXT NOT NULL,
                created_at TEXT NOT NULL
            )""")
        Builder.load_string(KV)
        manager = ScreenManager()
        for screen in (Home(name="home"), Diagnose(name="diagnose"),
                       DTCPage(name="dtc"), History(name="history"),
                       About(name="about")):
            manager.add_widget(screen)
        return manager

    def go(self, name):
        self.root.current = name

    def save_symptom(self, text):
        text = text.strip()
        page = self.root.get_screen("diagnose")
        if not text:
            page.ids.result.text = "تکایە سەرەتا وەسفی کێشەکە بنووسە."
            return
        with sqlite3.connect(self.db_path) as con:
            con.execute("INSERT INTO history(symptom, created_at) VALUES (?, ?)",
                        (text, datetime.now().strftime("%Y-%m-%d %H:%M")))
        page.ids.symptom.text = ""
        page.ids.result.text = "کێشەکە بە سەرکەوتوویی پاشەکەوت کرا."

    def lookup_dtc(self, raw):
        code = raw.strip().upper()
        page = self.root.get_screen("dtc")
        if not code:
            page.ids.answer.text = "تکایە کۆدی DTC بنووسە."
        elif code in DTC:
            page.ids.answer.text = code + " — " + DTC[code] + "\\n\\nئەم ڕێنماییە سەرەتاییە؛ کۆدەکە لە مۆدێل و ECU ـی ئۆتۆمبێلەکەتدا پشتڕاست بکەرەوە."
        else:
            page.ids.answer.text = "کۆدی " + code + " لە لیستی ناوخۆیی ئەپەکەدا نییە. بە ئامێری دیاگنۆستیکی گونجاو پشکنینی بکە."

    def open_history(self):
        with sqlite3.connect(self.db_path) as con:
            rows = con.execute("SELECT symptom, created_at FROM history ORDER BY id DESC").fetchall()
        page = self.root.get_screen("history")
        page.ids.records.text = ("\\n\\n".join(date + "\\n" + symptom for symptom, date in rows)
                                  if rows else "هێشتا هیچ کێشەیەک تۆمار نەکراوە.")
        self.go("history")

    def clear_history(self):
        with sqlite3.connect(self.db_path) as con:
            con.execute("DELETE FROM history")
        self.open_history()


if __name__ == "__main__":
    DLSHADActrosApp().run()
