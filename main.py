import sqlite3
from datetime import datetime
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window

DB = "actros.db"

def database():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS history
    (id INTEGER PRIMARY KEY, symptom TEXT, date TEXT)""")
    con.commit()
    con.close()

class Home(Screen):
    pass

class Diagnose(Screen):
    def analyze(self):
        symptom = self.ids.symptom.text.strip()
        if not symptom:
            self.ids.result.text = "تکایە نیشانەی کێشەکە بنووسە."
            return

        con = sqlite3.connect(DB)
        con.execute(
            "INSERT INTO history(symptom,date) VALUES(?,?)",
            (symptom, datetime.now().isoformat())
        )
        con.commit()
        con.close()

        self.ids.result.text = "کێشەکە تۆمارکرا:\n" + symptom

class DTC(Screen):
    codes = {
        "P0401": "کێشەی جریان لە EGR",
        "P0101": "کێشەی سنسەری MAF",
        "P0299": "فشاری توربۆ کەمە"
    }

    def search_code(self):
        code = self.ids.code.text.strip().upper()
        self.ids.answer.text = self.codes.get(
            code, "کۆدەکە لە بنکەدراوەی سەرەتایی نییە."
        )

class History(Screen):
    def load_history(self):
        con = sqlite3.connect(DB)
        rows = con.execute(
            "SELECT symptom,date FROM history ORDER BY id DESC"
        ).fetchall()
        con.close()

        self.ids.records.text = "\n\n".join(
            [date[:16] + "\n" + symptom for symptom, date in rows]
        ) or "هێشتا هیچ کێشەیەک تۆمار نەکراوە."

KV = """
ScreenManager:
    Home:
        name: "home"
    Diagnose:
        name: "diagnose"
    DTC:
        name: "dtc"
    History:
        name: "history"

<Home>:
    BoxLayout:
        orientation: "vertical"
        padding: 18
        spacing: 12
        Label:
            text: "[b]DLSHAD ACTROS[/b]"
            markup: True
            font_size: "27sp"
        Label:
            text: "یاریدەدەری تەکنیکی Mercedes-Benz Actros"
        Label:
            text: "Actros 1846 MP2 | 2007"
        Button:
            text: "شیکردنەوەی کێشە"
            on_release: app.root.current = "diagnose"
        Button:
            text: "پشکنینی کۆدی DTC"
            on_release: app.root.current = "dtc"
        Button:
            text: "مێژووی کێشەکان"
            on_release:
                app.root.get_screen("history").load_history()
                app.root.current = "history"

<Diagnose>:
    BoxLayout:
        orientation: "vertical"
        padding: 16
        spacing: 12
        Label:
            text: "شیکردنەوەی کێشە"
        TextInput:
            id: symptom
            hint_text: "نیشانەی کێشەکە بنووسە..."
        Button:
            text: "تۆمارکردن"
            on_release: root.analyze()
        Label:
            id: result
            text: "ئەنجام"
        Button:
            text: "گەڕانەوە"
            on_release: app.root.current = "home"

<DTC>:
    BoxLayout:
        orientation: "vertical"
        padding: 16
        spacing: 12
        Label:
            text: "DTC ERROR CODES"
        TextInput:
            id: code
            hint_text: "وەک P0401"
            multiline: False
        Button:
            text: "پشکنین"
            on_release: root.search_code()
        Label:
            id: answer
            text: "ئەنجام"
        Button:
            text: "گەڕانەوە"
            on_release: app.root.current = "home"

<History>:
    BoxLayout:
        orientation: "vertical"
        padding: 16
        spacing: 12
        Label:
            text: "مێژووی کێشەکان"
        ScrollView:
            Label:
                id: records
                text: "هیچ کێشەیەک نییە"
                size_hint_y: None
                height: self.texture_size[1] + 30
                text_size: self.width, None
        Button:
            text: "گەڕانەوە"
            on_release: app.root.current = "home"
"""

class ActrosApp(App):
    def build(self):
        database()
        Window.clearcolor = (0.04, 0.07, 0.10, 1)
        return Builder.load_string(KV)

if __name__ == "__main__":
    ActrosApp().run()
