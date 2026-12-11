[app]
title = 随手记账
package.name = accountbook
package.domain = org.example
version = 1.0

source.dir = .
source.include_exts = py,png,jpg,ttf,otf,ttc
source.exclude_dirs = .github, bin, .buildozer, __pycache__

requirements = python3, kivy==2.3.0, sqlite3

android.api = 32
android.minapi = 24
android.archs = arm64-v8a
android.ndk_path = /usr/local/lib/android/sdk/ndk/27.3.13750724

android.permissions =
android.allow_backup = True

orientation = portrait

[buildozer]
log_level = 2
warn_on_root = 1
