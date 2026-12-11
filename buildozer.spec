[app]
title = 随手记账
package.name = accountbook
package.domain = org.example
version = 1.0

source.dir = .
source.include_exts = py,png,jpg,ttf,otf,ttc
source.exclude_dirs = .github, bin, .buildozer, __pycache__

requirements = python3, kivy==2.3.0, sqlite3

android.api = 33
android.minapi = 24
android.build_tools_version = 34.0.0
android.archs = arm64-v8a

android.permissions =
android.allow_backup = True

orientation = portrait

[buildozer]
log_level = 2
warn_on_root = 1
