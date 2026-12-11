# -*- coding: utf-8 -*-
"""中文字体加载：优先使用项目内 fonts/ 目录的中文字体，
找不到则回退 Kivy 默认字体。避免安卓端中文乱码/缺字。

用法：在需要显示中文的控件上设置 font_name = get_cn_font()
"""
import os
from kivy.core.text import LabelBase
from kivy.config import Config

_FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "fonts")
_REGISTERED = False

# 候选中文字体文件名（按优先级）
CANDIDATES = [
    "NotoSansCJK-Regular.ttc",
    "NotoSansSC-Regular.otf",
    "SourceHanSansSC-Regular.otf",
    "DroidSansFallback.ttf",
    "msyh.ttc",
    "simhei.ttf",
]


def _find_font():
    if not os.path.isdir(_FONT_DIR):
        return None
    for name in CANDIDATES:
        path = os.path.join(_FONT_DIR, name)
        if os.path.isfile(path):
            return path
    return None


def get_cn_font():
    """返回可用于 Kivy font_name 的字体名。"""
    global _REGISTERED
    path = _find_font()
    if not path:
        return "Roboto"  # 回退默认
    if not _REGISTERED:
        try:
            LabelBase.register(name="CNFont", fn_regular=path)
            _REGISTERED = True
        except Exception:
            return "Roboto"
    return "CNFont"
