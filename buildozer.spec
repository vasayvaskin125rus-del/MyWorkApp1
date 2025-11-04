[app]
title = MyWorkApp
package.name = myworkapp
package.domain = org.myworkapp

version = 1.0.0
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt,json

requirements = python3, kivy==2.1.0, kivymd==1.1.1, sqlite3, openssl, certifi

[buildozer]
log_level = 2

[android]
api = 33
minapi = 21
ndk = 25b
permissions = WRITE_EXTERNAL_STORAGE, READ_EXTERNAL_STORAGE

# Критически важные настройки для сборки
android.allow_backup = True
android.accept_sdk_license = True

[android:entrypoint]
main = main.py

[app:source.exclude_patterns]
.git,.github,bin,build,*.spec,*.pyc