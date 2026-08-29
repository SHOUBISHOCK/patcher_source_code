import os
from services.steam import get_steam_libraries, set_launch_options
from models.games import GAMES_META

CANDIDATE_FOLDERS = ["insurgency2", "insurgency"]

LAUNCH_OPTION = "+r_hunkalloclightmaps 0"
APPID = GAMES_META["Insurgency 2"]["AppID"]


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
    if not os.path.exists(exe32):
        log("❌ insurgency.exe not found in that folder.")
        return False

    log(f"➡️ Setting Steam launch options for AppID {APPID}: {LAUNCH_OPTION}")
    if not set_launch_options(APPID, LAUNCH_OPTION, log):
        return False

    log("✅ X64 fix applied successfully.")
    log("ℹ️ If Steam is currently running, restart it for the change to take effect.")
    return True
