[app]
title = TechTok Battle
package.name = techtokbattle
package.domain = org.techtok
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3==3.10.12,hostpython3==3.10.12,kivy==2.3.0,pyjnius==1.5.0,pygame
orientation = portrait
fullscreen = 1

android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a

p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1