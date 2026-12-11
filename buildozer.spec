[app]
title = 随手记账
package.name = accountbook
package.domain = org.example
version = 1.0

source.dir = .
source.include_exts = py,png,jpg,ttf,otf,ttc
source.exclude_dirs = .github, bin, .buildozer, __pycache__

requirements = python3, kivy==2.3.0, sqlite3

# 用 buildozer 最稳定的 API 33（可装在安卓16手机上，向下兼容）
android.api = 33
android.minapi = 24
android.archs = arm64-v8a

# 应用私有目录存储（数据库），无需联网
android.permissions =
android.allow_backup = True

# 竖屏
orientation = portrait

[buildozer]
log_level = 2
warn_on_root = 1
