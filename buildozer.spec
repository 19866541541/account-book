[app]
title = 随手记账
package.name = accountbook
package.domain = org.example
version = 1.0

# 只打包应用代码，排除 CI 与构建产物目录
source.dir = .
source.include_exts = py,png,jpg,ttf,otf,ttc
source.exclude_dirs = .github, bin, .buildozer, __pycache__

requirements = python3, kivy==2.3.0, sqlite3

# 安卓 16 适配：用 buildozer 已验证的稳定工具链（API 35 + NDK 26b）
# 该组合可在安卓 16 (API 36) 设备上正常安装运行
android.api = 35
android.minapi = 24
android.ndk = 26.1.10909125
android.sdk = 35
android.arch = arm64-v8a

# 应用私有目录存储（数据库），无需联网
android.permissions =
android.allow_backup = True

# 竖屏
orientation = portrait

[buildozer]
log_level = 2
warn_on_root = 1
