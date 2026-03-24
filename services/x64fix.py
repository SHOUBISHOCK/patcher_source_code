import os
from services.steam import get_steam_libraries

CANDIDATE_FOLDERS = ["insurgency2", "insurgency"]


def find_insurgency():
    libs = get_steam_libraries()
    for lib in libs:
        for folder in CANDIDATE_FOLDERS:
            path = os.path.join(lib, "steamapps", "common", folder)
            if os.path.isdir(path):
                return path
    return None


def apply_x64_fix(log):
    path = find_insurgency()

    if not path:
        log("❌ Insurgency not found.")
        log("   Searched: steamapps/common/insurgency2 and insurgency")
        log("   Make sure Steam libraries are detected correctly.")
        return False

    log(f"📁 Found: {path}")

    exe32 = os.path.join(path, "insurgency.exe")
    exe64 = os.path.join(path, "insurgency_x64.exe")
    exe32_backup_name = os.path.join(path, "insurgency_x32.exe")

    if not os.path.exists(exe64):
        log("❌ insurgency_x64.exe not found.")
        return False

    try:
        if os.path.exists(exe32):
            if not os.path.exists(exe32_backup_name):
                log("➡️ Renaming insurgency.exe → insurgency_x32.exe")
                os.rename(exe32, exe32_backup_name)
            else:
                log("⚠️ insurgency_x32.exe already exists (skipped).")

        log("➡️ Renaming insurgency_x64.exe → insurgency.exe")
        os.rename(exe64, exe32)

        log("✅ X64 fix applied successfully.")
        return True

    except Exception as e:
        log(f"❌ Error: {str(e)}")
        return False
