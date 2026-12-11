# -*- coding: utf-8 -*-
"""记账页（Kivy）：快速录入 + 当月账单列表。"""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle
from datetime import datetime, timedelta
from storage import (
    EXPENSE_CATEGORIES, INCOME_CATEGORIES, add_record,
    delete_record, list_records, month_summary
)

ACCENT = (0.24, 0.5, 1, 1)
RED = (0.9, 0.28, 0.3, 1)
GREEN = (0.19, 0.64, 0.42, 1)
CARD = (0.96, 0.96, 0.97, 1)
INK = (0.13, 0.14, 0.19, 1)
MUTED = (0.6, 0.63, 0.68, 1)


def card(widget):
    with widget.canvas.before:
        Color(*CARD)
        widget._rect = RoundedRectangle(radius=[12])
    def _update(*_):
        widget._rect.size = widget.size
        widget._rect.pos = widget.pos
    widget.bind(size=_update, pos=_update)
    return widget


class EntryView(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", spacing=8, padding=14, **kw)
        self.kind = "expense"
        self._build()
        self.refresh()

    def _build(self):
        self.month_label = Label(markup=True, size_hint_y=None, height=24,
                                 halign="left", color=INK)
        self.month_label.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.add_widget(self.month_label)

        self.balance_label = Label(markup=True, size_hint_y=None, height=20,
                                   halign="left", color=MUTED, font_size="12sp")
        self.balance_label.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.add_widget(self.balance_label)

        # 支出/收入切换
        row = BoxLayout(size_hint_y=None, height=42, spacing=8)
        self.btn_expense = Button(text="支出", background_color=RED,
                                  bold=True)
        self.btn_income = Button(text="收入", background_color=(0.7, 0.7, 0.7, 1))
        self.btn_expense.bind(on_press=lambda _: self._set_kind("expense"))
        self.btn_income.bind(on_press=lambda _: self._set_kind("income"))
        row.add_widget(self.btn_expense)
        row.add_widget(self.btn_income)
        self.add_widget(row)

        self.amount_input = TextInput(hint_text="输入金额，如 35.5",
                                      input_filter="float", multiline=False,
                                      font_size="22sp", size_hint_y=None,
                                      height=52)
        self.add_widget(self.amount_input)

        self.cat_box = BoxLayout(size_hint_y=None, height=120, spacing=6)
        self.add_widget(self.cat_box)

        row2 = BoxLayout(size_hint_y=None, height=42, spacing=8)
        self.note_input = TextInput(hint_text="备注（可选）", multiline=False,
                                     font_size="14sp")
        self.today_btn = Button(text="今天", size_hint_x=None, width=80,
                                font_size="13sp")
        row2.add_widget(self.note_input)
        row2.add_widget(self.today_btn)
        self.add_widget(row2)

        self.save_btn = Button(text="保存记录", size_hint_y=None, height=48,
                               background_color=ACCENT, bold=True,
                               font_size="17sp")
        self.save_btn.bind(on_press=lambda _: self._save())
        self.add_widget(self.save_btn)

        self.add_widget(Label(text="—— 本月账单 ——", size_hint_y=None,
                              height=22, color=MUTED, font_size="12sp"))

        self.scroll = ScrollView()
        self.list_box = BoxLayout(orientation="vertical", spacing=6,
                                  size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        self.scroll.add_widget(self.list_box)
        self.add_widget(self.scroll)

        self._build_categories(EXPENSE_CATEGORIES)

    def _set_kind(self, kind):
        self.kind = kind
        if kind == "expense":
            self.btn_expense.background_color = RED
            self.btn_income.background_color = (0.7, 0.7, 0.7, 1)
            self.save_btn.background_color = RED
            self._build_categories(EXPENSE_CATEGORIES)
        else:
            self.btn_income.background_color = GREEN
            self.btn_expense.background_color = (0.7, 0.7, 0.7, 1)
            self.save_btn.background_color = GREEN
            self._build_categories(INCOME_CATEGORIES)

    def _build_categories(self, categories):
        self.cat_box.clear_widgets()
        self.cat_buttons = []
        for name in categories:
            b = Button(text=name, font_size="13sp",
                       background_color=(0.85, 0.87, 0.9, 1))
            b.bind(on_press=lambda btn, n=name: self._pick_category(btn))
            self.cat_box.add_widget(b)
        if self.cat_box.children:
            self._pick_category(self.cat_box.children[0])

    def _pick_category(self, btn):
        self.selected_category = btn.text
        for b in self.cat_box.children:
            b.background_color = ACCENT if b is btn else (0.85, 0.87, 0.9, 1)

    def _save(self):
        try:
            amount = float(self.amount_input.text)
            assert amount > 0
        except (ValueError, AssertionError):
            self.save_btn.text = "请输入有效金额"
            from kivy.clock import Clock
            Clock.schedule_once(
                lambda _: setattr(self.save_btn, "text", "保存记录"), 1.2)
            return
        date = datetime.now().strftime("%Y-%m-%d")
        add_record(self.kind, getattr(self, "selected_category", "其他"),
                   amount, self.note_input.text.strip(), date)
        self.amount_input.text = ""
        self.note_input.text = ""
        self.refresh()

    def refresh(self):
        month = datetime.now().strftime("%Y-%m")
        self.month_label.text = f"[b]{month} 记账[/b]"
        expense, income = month_summary(month)
        self.balance_label.text = (
            f"本月支出 [color=#E5484D]¥{expense:,.2f}[/color]  "
            f"收入 [color=#30A46C]¥{income:,.2f}[/color]  "
            f"结余 ¥{income - expense:,.2f}")
        self.list_box.clear_widgets()
        records = list_records(month)
        if not records:
            self.list_box.add_widget(
                Label(text="还没有账单，快记一笔吧～", color=MUTED,
                      size_hint_y=None, height=60))
            return
        for r in records:
            self.list_box.add_widget(self._row(r))

    def _row(self, r):
        w = BoxLayout(size_hint_y=None, height=56, spacing=6, padding=[8, 6])
        color = "#E5484D" if r["kind"] == "expense" else "#30A46C"
        sign = "-" if r["kind"] == "expense" else "+"
        info = Label(markup=True, halign="left", valign="middle",
                     text=f"{r['category']}\n[size=10sp][color=#9AA0A6]"
                     f"{r['date'][5:]}{('　' + r['note']) if r['note'] else ''}"
                     f"[/color][/size]", font_size="13sp")
        info.bind(size=lambda w, s: setattr(w, "text_size", s))
        amt = Label(markup=True, text=f"{sign}¥{r['amount']:,.2f}",
                    color=(1, 1, 1, 1) if False else None, font_size="14sp",
                    size_hint_x=None, width=90, valign="middle")
        amt.text = f"[color={color}][b]{sign}¥{r['amount']:,.2f}[/b][/color]"
        del_btn = Button(text="删", size_hint_x=None, width=44,
                         background_color=(0.8, 0.3, 0.3, 1), font_size="12sp")
        del_btn.bind(on_press=lambda _: self._del(r["id"]))
        w.add_widget(info)
        w.add_widget(amt)
        w.add_widget(del_btn)
        return card(w)

    def _del(self, rid):
        delete_record(rid)
        self.refresh()
