[app]

# ──────────────────────────────────────────────────────────────────────────
# Información de la aplicación
# ──────────────────────────────────────────────────────────────────────────
title = 8-Puzzle Hopfield
package.name = puzzle8hopfield
package.domain = org.computacionblanda

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json

version = 1.0.0

# ──────────────────────────────────────────────────────────────────────────
# Dependencias Python
# ──────────────────────────────────────────────────────────────────────────
requirements = python3==3.11.9,hostpython3==3.11.9,kivy==2.3.0,numpy

p4a.branch = v2024.01.21

# ──────────────────────────────────────────────────────────────────────────
# Orientación y pantalla
# ──────────────────────────────────────────────────────────────────────────
orientation = portrait
fullscreen = 0

# ──────────────────────────────────────────────────────────────────────────
# Android
# ──────────────────────────────────────────────────────────────────────────
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.ndk = 25b
android.ndk_api = 24
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a

# Habilita soporte para grandes binarios (numpy)
android.enable_androidx = True

# ──────────────────────────────────────────────────────────────────────────
# iOS (opcional)
# ──────────────────────────────────────────────────────────────────────────
# ios.kivy_ios_url = https://github.com/kivy/kivy-ios
# ios.kivy_ios_branch = master

# ──────────────────────────────────────────────────────────────────────────
# Buildozer
# ──────────────────────────────────────────────────────────────────────────
[buildozer]
log_level = 2
warn_on_root = 1