[app]
title = Arch Cava
package.name = archcava
package.domain = org.archcava
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,mp3
version = 1.0
requirements = python3,kivy,numpy,pyjnius,android
orientation = portrait
fullscreen = 0

android.permissions = RECORD_AUDIO,MODIFY_AUDIO_SETTINGS,SYSTEM_ALERT_WINDOW
android.api = 33
android.minapi = 24
android.build_tools = 34.0.0
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
