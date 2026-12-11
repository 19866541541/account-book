# -*- coding: utf-8 -*-
"""随手记账 —— Kivy 主入口。
桌面调试运行：python main.py
打包成安卓 APK：在 Linux 下执行 buildozer android debug（见 buildozer.spec）
"""
from kivy.app import App
from kivy.config import Config
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.screenmanager import ScreenManager, Screen, NoTransition
from storage import init_db
from ui.entry_view import EntryView
from ui.stats_view import StatsView
from ui.font_utils import get_cn_font, _find_font

# 全局应用中文字体（找不到字体文件时自动回退默认，不影响运行）
_cn_path = _find_font()
if _cn_path:
    Config.set("kivy", "default_font", ["CNFont", _cn_path, "", ""])

ACCENT = (0.24, 0.5, 1, 1)
NAVY = (0.12, 0.14, 0.19, 1)


class Root(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", spacing=0, **kw)
        self.sm = ScreenManager(transition=NoTransition())
        entry_screen = Screen(name="entry")
        entry_screen.add_widget(EntryView())
        stats_screen = Screen(name="stats")
        stats_screen.add_widget(StatsView())
        self.sm.add_widget(entry_screen)
        self.sm.add_widget(stats_screen)
        self.add_widget(self.sm)

        bar = BoxLayout(size_hint_y=None, height=56, padding=[8, 6],
                        spacing=8)
        bar.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with bar.canvas.before:
            Color(*NAVY)
            bar._bg = Rectangle(pos=bar.pos, size=bar.size)
        bar.bind(pos=lambda w, s: setattr(bar._bg, "pos", s),
                 size=lambda w, s: setattr(bar._bg, "size", s))

        self.tab_entry = Button(text="✏️ 记账", bold=True, font_size="15sp")
        self.tab_stats = Button(text="📊 统计", bold=True, font_size="15sp")
        self.tab_entry.bind(on_press=lambda _: self._switch("entry"))
        self.tab_stats.bind(on_press=lambda _: self._switch("stats"))
        bar.add_widget(self.tab_entry)
        bar.add_widget(self.tab_stats)
        self.add_widget(bar)
        self._switch("entry")

    def _switch(self, name):
        self.sm.current = name
        self.tab_entry.background_color = ACCENT if name == "entry" else (
            0.2, 0.22, 0.28, 1)
        self.tab_stats.background_color = ACCENT if name == "stats" else (
            0.2, 0.22, 0.28, 1)
        if name == "entry":
            self.sm.get_screen("entry").children[0].refresh()
        else:
            self.sm.get_screen("stats").children[0].refresh()


class AccountBookApp(App):
    def build(self):
        self.title = "随手记账"
        return Root()


if __name__ == "__main__":
    init_db()
    AccountBookApp().run()
