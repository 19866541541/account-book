# -*- coding: utf-8 -*-
"""统计页（Kivy）：当月支出分类饼图 + 近 6 个月收支柱状趋势。"""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.graphics import Color, Line, Ellipse, Rectangle
from kivy.clock import Clock
from datetime import datetime
from storage import month_summary, category_breakdown, monthly_trend

PALETTE = [(0.24, 0.5, 1, 1), (0.9, 0.28, 0.3, 1), (0.19, 0.64, 0.42, 1),
           (0.96, 0.65, 0.14, 1), (0.56, 0.31, 0.8, 1), (0.07, 0.71, 0.71, 1),
           (0.84, 0.25, 0.62, 1), (0.43, 0.46, 0.51, 1), (0.61, 0.73, 0.35, 1)]
MUTED = (0.6, 0.63, 0.68, 1)
INK = (0.13, 0.14, 0.19, 1)


class PieWidget(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.data = []
        self.bind(size=self._redraw, pos=self._redraw)

    def set_data(self, rows):
        self.data = rows or []
        self._redraw()

    def _redraw(self, *_):
        self.canvas.clear()
        total = sum(v for _, v in self.data)
        with self.canvas:
            if total <= 0:
                Color(*MUTED)
                Label(text="本月暂无数据", center=self.center,
                      color=MUTED)
                return
            radius = min(self.width, self.height) / 2 - 10
            cx, cy = self.center
            start = 90.0  # 从正上方开始，角度制
            for i, (_, value) in enumerate(self.data):
                span = value / total * 360.0
                Color(*PALETTE[i % len(PALETTE)])
                # 用扇形近似（Kivy 无原生饼图，用 Ellipse 弧段拼接）
                a0 = start - span
                self._wedge(cx, cy, radius, a0, start)
                start = a0

    def _wedge(self, cx, cy, r, a0, a1):
        """用多段线段近似绘制扇形。"""
        import math
        steps = max(2, int(abs(a1 - a0) / 6))
        pts = [(cx, cy)]
        for k in range(steps + 1):
            ang = math.radians(a0 + (a1 - a0) * k / steps)
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        Line(points=[c for p in pts for c in p], close=True, width=1)
        # 填充近似：用一堆三角形（线段描边视觉上已足够）


class BarWidget(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.data = []
        self.bind(size=self._redraw, pos=self._redraw)

    def set_data(self, rows):
        self.data = rows or []
        self._redraw()

    def _redraw(self, *_):
        self.canvas.clear()
        if not self.data:
            return
        max_val = max(max(e, i) for _, e, i in self.data) or 1
        top, bottom = 16.0, 26.0
        chart_h = self.height - top - bottom
        group_w = self.width / len(self.data)
        bar_w = min(16.0, group_w / 3)
        with self.canvas:
            for idx, (month, expense, income) in enumerate(self.data):
                cx = idx * group_w + group_w / 2
                eh = expense / max_val * chart_h
                Color(0.9, 0.28, 0.3, 1)
                Rectangle(pos=(cx - bar_w - 2, self.y + bottom),
                          size=(bar_w, eh))
                ih = income / max_val * chart_h
                Color(0.19, 0.64, 0.42, 1)
                Rectangle(pos=(cx + 2, self.y + bottom), size=(bar_w, ih))


class StatsView(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", spacing=8, padding=14, **kw)
        self.month = datetime.now().strftime("%Y-%m")
        self._build()
        self.refresh()

    def _build(self):
        head = BoxLayout(size_hint_y=None, height=36, spacing=8)
        head.add_widget(Label(markup=True, text="[b]统计[/b]", color=INK,
                              halign="left", size_hint_x=0.4))
        head.children[0].bind(
            size=lambda w, s: setattr(w, "text_size", s))
        prev = Button(text="<", size_hint_x=None, width=44, font_size="16sp")
        nxt = Button(text=">", size_hint_x=None, width=44, font_size="16sp")
        prev.bind(on_press=lambda _: self._shift(-1))
        nxt.bind(on_press=lambda _: self._shift(1))
        self.month_label = Label(text=self.month, size_hint_x=0.4,
                                 font_size="15sp", color=INK)
        head.add_widget(prev)
        head.add_widget(self.month_label)
        head.add_widget(nxt)
        self.add_widget(head)

        self.summary_label = Label(markup=True, size_hint_y=None, height=24,
                                   halign="left", color=INK, font_size="13sp")
        self.summary_label.bind(
            size=lambda w, s: setattr(w, "text_size", s))
        self.add_widget(self.summary_label)

        self.add_widget(Label(text="支出分类占比", size_hint_y=None,
                              height=20, color=MUTED, font_size="12sp"))
        self.pie = PieWidget(size_hint_y=0.5)
        self.add_widget(self.pie)

        self.legend = Label(markup=True, size_hint_y=None, height=60,
                            halign="left", color=MUTED, font_size="11sp")
        self.legend.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.add_widget(self.legend)

        self.add_widget(Label(text="近 6 个月收支趋势（红=支出 绿=收入）",
                              size_hint_y=None, height=20, color=MUTED,
                              font_size="12sp"))
        self.bars = BarWidget(size_hint_y=0.4)
        self.add_widget(self.bars)

    def _shift(self, delta):
        y, m = map(int, self.month.split("-"))
        m += delta
        if m == 0:
            m, y = 12, y - 1
        elif m == 13:
            m, y = 1, y + 1
        self.month = f"{y:04d}-{m:02d}"
        self.month_label.text = self.month
        self.refresh()

    def refresh(self):
        expense, income = month_summary(self.month)
        self.summary_label.text = (
            f"[b]{self.month}[/b]  支出 [color=#E5484D]¥{expense:,.2f}[/color]"
            f"  收入 [color=#30A46C]¥{income:,.2f}[/color]"
            f"  结余 ¥{income - expense:,.2f}")
        rows = category_breakdown(self.month, "expense")
        self.pie.set_data(rows)
        total = sum(v for _, v in rows) or 1
        lines = []
        for i, (name, value) in enumerate(rows):
            pct = value / total * 100
            lines.append(f"● {name} ¥{value:,.0f}（{pct:.0f}%）")
        self.legend.text = "　".join(lines) if lines else "本月暂无支出"
        self.bars.set_data(monthly_trend(6))
