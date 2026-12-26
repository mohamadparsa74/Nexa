import re
from pathlib import Path

PKG = "com.nexa.app"
API_ID = "2880224"
API_HASH = "58f48230fbcf37ffb844ad36c982c86d"

def edit(path, old, new):
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if old not in text:
        raise SystemExit(f"Not found in {path}: {old!r}")
    p.write_text(text.replace(old, new), encoding="utf-8")

edit("gradle.properties", "APP_PACKAGE=org.telegram.messenger", f"APP_PACKAGE={PKG}")
edit("TMessagesProj/src/main/res/values/strings.xml",
     '<string name="AppName">Telegram</string>', '<string name="AppName">Nexa</string>')

vars_java = "TMessagesProj/src/main/java/org/telegram/messenger/BuildVars.java"
p = Path(vars_java)
text = p.read_text(encoding="utf-8")
text = re.sub(r"APP_ID = \d+;", f"APP_ID = {API_ID};", text)
text = re.sub(r'APP_HASH = "[0-9a-f]+";', f'APP_HASH = "{API_HASH}";', text)
p.write_text(text, encoding="utf-8")
# features that only work with the official package name
edit(vars_java, "CHECK_UPDATES = true", "CHECK_UPDATES = false")
edit(vars_java, "IS_BILLING_UNAVAILABLE = false", "IS_BILLING_UNAVAILABLE = true")
edit(vars_java, "SUPPORTS_PASSKEYS = true", "SUPPORTS_PASSKEYS = false")
edit(vars_java, "SUPPORTS_FPNV = true", "SUPPORTS_FPNV = false")

# separate Android account type, so it can live next to official Telegram
for f in ["auth.xml", "sync_contacts.xml"]:
    edit(f"TMessagesProj/src/main/res/xml/{f}",
         'accountType="org.telegram.messenger"', f'accountType="{PKG}"')
edit("TMessagesProj/src/main/res/xml/auth_menu.xml",
     'targetPackage="org.telegram.messenger"', f'targetPackage="{PKG}"')
edit("TMessagesProj/src/main/java/org/telegram/messenger/ContactsController.java",
     '"org.telegram.messenger"', f'"{PKG}"')

# placeholder Firebase entries (push notifications need your own Firebase file later)
for f in ["TMessagesProj/google-services.json", "TMessagesProj_App/google-services.json"]:
    edit(f, '"package_name": "org.telegram.messenger', f'"package_name": "{PKG}')

# build only arm64 (much faster)
edit("TMessagesProj_App/build.gradle",
     'abiFilters "armeabi-v7a", "arm64-v8a", "x86", "x86_64"', 'abiFilters "arm64-v8a"')
edit("TMessagesProj/build.gradle",
     "        multiDexEnabled true\n\n        externalNativeBuild {",
     '        multiDexEnabled true\n        ndk { abiFilters "arm64-v8a" }\n\n        externalNativeBuild {')
print("Nexa patch applied")
