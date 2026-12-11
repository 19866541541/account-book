[app]
title = 随手记账
package.name = accountbook
package.domain = org.example
version = 1.0

source.dir = .
source.include_exts = py,png,jpg,ttf,otf,ttc
source.exclude_dirs = .github, bin, .buildozer, __pycache__

requirements = python3, kivy==2.3.0, sqlite3

# 安卓 16 适配工具链
android.api = 35
android.minapi = 24
android.ndk = 28c
# 钉死真实存在的稳定 build-tools，避免自动下载不存在的 rc 预览版
android.build_tools = 34.0.0
android.archs = arm64-v8a

# 应用私有目录存储（数据库），无需联网
android.permissions =
android.allow_backup = True

# 竖屏
orientation = portrait

[buildozer]
log_level = 2
warn_on_root = 1
