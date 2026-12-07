[app]

title = HabitPulse
package.name = habitpulse
package.domain = org.habitpulse

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,db
source.exclude_dirs = tests, bin, .venv, venv, __pycache__, prototipo, .buildozer

version = 1.0.0

requirements = python3,kivy==2.3.1,kivymd==1.2.0,pillow,sqlite3

orientation = landscape
fullscreen = 0

android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True

[buildozer]

log_level = 2
warn_on_root = 0
