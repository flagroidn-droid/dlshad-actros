
pkg update -y && pkg install -y python git zip

mkdir -p ~/dlshad-actros/.github/workflows
cd ~/dlshad-actros

cat > main.py <<'PY'
import sqlite3
from datetime import datetime
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.utils import platform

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
        con.execute("INSERT INTO history(symptom,date) VALUES(?,?)",
                    (symptom, datetime.now().isoformat()))
        con.commit()
        con.close()
        self.ids.result.text = (
            "کێشەکە تۆمارکرا.\n\n"
            "نیشانە: " + symptom +
            "\n\nئەم وەشانە هێشتا AIی ڕاستەقینەی تێدا نییە. "
            "بۆ دیاریکردنی هۆکار، کۆدی دیاگنۆستیک و پشکنینی فنی پێویستە."
        )

class DTC(Screen):
    codes = {
        "P0401": "کەمبوونی جریان لە سیستەمی EGR. ڤاڵڤ، ڕێڕەوی EGR و سنسەرەکان بپشکنە.",
        "P0101": "داتای MAF نائاساییە. فلتەری هەوا، وایەر و سنسەر بپشکنە.",
        "P0299": "فشاری توربۆ کەمە. بۆری فشار، لیک و سنسەرەکان بپشکنە."
    }

    def search_code(self):
        code = self.ids.code.text.strip().upper()
        self.ids.answer.text = self.codes.get(
            code, "ئەم کۆدە لە بنکەدراوەی سەرەتایی ئەپەکەدا نییە. بە دیاگنۆستیکی گونجاو پشتڕاستی بکەرەوە."
        )

class History(Screen):
    def load_history(self):
        con = sqlite3.connect(DB)
        rows = con.execute(
            "SELECT symptom,date FROM history ORDER BY id DESC"
        ).fetchall()
        con.close()
        self.ids.records.text = "\n\n".join(
            [f"{date[:16]}\n{text}" for text, date in rows]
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
        canvas.before:
            Color:
                rgba: 0.04, 0.07, 0.10, 1
            Rectangle:
                pos: self.pos
                size: self.size
        Label:
            text: "[b]DLSHAD ACTROS[/b]"
            markup: True
            font_size: "27sp"
            color: 0.9, 0.66, 0.22, 1
            size_hint_y: .18
        Label:
            text: "یاریدەدەری تەکنیکی Mercedes-Benz Actros"
            font_size: "14sp"
        Label:
            text: "Actros 1846 MP2 | 2007"
            color: 0.9, 0.66, 0.22, 1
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
        Label:
            text: "DLSHAD ACTROS • Version 1.0"
            size_hint_y: .15

<Diagnose>:
    BoxLayout:
        orientation: "vertical"
        padding: 16
        spacing: 12
        Label:
            text: "[b]شیکردنەوەی کێشە[/b]"
            markup: True
            font_size: "23sp"
            size_hint_y: .15
        TextInput:
            id: symptom
            hint_text: "نیشانەی کێشەکە بنووسە..."
            multiline: True
        Button:
            text: "شیکاری و تۆمارکردن"
            size_hint_y: .15
            on_release: root.analyze()
        Label:
            id: result
            text: "ئەنجامی شیکردنەوە لێرە دەردەکەوێت."
            text_size: self.width, None
            halign: "center"
            valign: "middle"
        Button:
            text: "گەڕانەوە"
            size_hint_y: .12
            on_release: app.root.current = "home"

<DTC>:
    BoxLayout:
        orientation: "vertical"
        padding: 16
        spacing: 12
        Label:
            text: "[b]DTC ERROR CODES[/b]"
            markup: True
            font_size: "22sp"
            size_hint_y: .15
        TextInput:
            id: code
            hint_text: "کۆدی هەڵە وەک P0401"
            multiline: False
            size_hint_y: .15
        Button:
            text: "پشکنین"
            size_hint_y: .15
            on_release: root.search_code()
        Label:
            id: answer
            text: "ئەنجامی کۆدی هەڵە لێرە دەردەکەوێت."
            text_size: self.width, None
            halign: "center"
        Button:
            text: "گەڕانەوە"
            size_hint_y: .12
            on_release: app.root.current = "home"

<History>:
    BoxLayout:
        orientation: "vertical"
        padding: 16
        spacing: 12
        Label:
            text: "[b]مێژووی کێشەکان[/b]"
            markup: True
            font_size: "22sp"
            size_hint_y: .15
        ScrollView:
            Label:
                id: records
                text: "هیچ کێشەیەک نییە."
                size_hint_y: None
                height: self.texture_size[1] + 30
                text_size: self.width, None
        Button:
            text: "گەڕانەوە"
            size_hint_y: .12
            on_release: app.root.current = "home"
"""

class ActrosApp(App):
    def build(self):
        database()
        Window.clearcolor = (0.04, 0.07, 0.10, 1)
        return Builder.load_string(KV)

if __name__ == "__main__":
    ActrosApp().run()
PY

cat > buildozer.spec <<'SPEC'
[app]
title = DLSHAD ACTROS
package.name = dlshadactros
package.domain = com.dlshad
source.dir = .
source.include_exts = py,kv,png,jpg,atlas
version = 1.0.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[app:android]
android.api = 35
android.minapi = 23
android.archs = arm64-v8a
android.permissions = INTERNET
SPEC

cat > .github/workflows/build.yml <<'YAML'
name: Build DLSHAD ACTROS APK

on:
  workflow_dispatch:
  push:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-22.04
    steps:
      - uses: actions/checkout@v4

      - name: Install system dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y \
            git zip unzip openjdk-17-jdk \
            python3-pip python3-venv \
            autoconf libtool pkg-config \
            zlib1g-dev libncurses5-dev \
            libncursesw5-dev libtinfo5 \
            cmake libffi-dev libssl-dev

      - name: Set up Java
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: 17

      - name: Install Buildozer
        run: |
          python3 -m pip install --user --upgrade pip
          python3 -m pip install --user buildozer cython==0.29.36

      - name: Build APK
        run: |
          export PATH="$HOME/.local/bin:$PATH"
          buildozer android debug

      - name: Upload APK
        uses: actions/upload-artifact@v4
        with:
          name: DLSHAD-ACTROS-APK
          path: bin/*.apk
          if-no-files-found: error
YAML

cat > README.md <<'TXT'
DLSHAD ACTROS
Python + Kivy Android application.

APK build:
1. Upload this project to a GitHub repository.
2. Open Actions.
3. Run "Build DLSHAD ACTROS APK".
4. Download the DLSHAD-ACTROS-APK artifact.
5. Extract the downloaded ZIP and install the APK.

Note: This is a starter application. Real AI diagnosis and
vehicle ECU/diagnostic hardware integration are not included yet.
TXT

zip -qr DLSHAD-ACTROS.zip main.py buildozer.spec README.md .github

echo ""
echo "=================================="
echo " DLSHAD ACTROS PROJECT CREATED"
echo "=================================="
echo "Project folder: ~/dlshad-actros"
echo "ZIP file: ~/dlshad-actros/DLSHAD-ACTROS.zip"
echo ""
ls -lh DLSHAD-ACTROS.zip

0

