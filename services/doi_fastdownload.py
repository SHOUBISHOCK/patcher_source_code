import os
from services.steam import get_steam_libraries, set_launch_options
from models.games import GAMES_META

CANDIDATE_FOLDERS = ["dayofinfamy"]

LAUNCH_OPTION = "-maxdownloadfilesizemb 1024"
APPID = GAMES_META["Day of Infamy"]["AppID"]


def find_dayofinfamy():
    libs = get_steam_libraries()
    for lib in libs:
        for folder in CANDIDATE_FOLDERS:
            path = os.path.join(lib, "steamapps", "common", folder)
            if os.path.isdir(path):
                return path
    return None


def apply_doi_fastdownload_fix(log):
    path = find_dayofinfamy()

    if not path:
        log("❌ Day of Infamy not found.")
        log("   Searched: steamapps/common/dayofinfamy")
        log("   Make sure Steam libraries are detected correctly.")
        return False

    log(f"📁 Found: {path}")

    exe = os.path.join(path, "dayofinfamy.exe")
    if not os.path.exists(exe):
        log("❌ dayofinfamy.exe not found in that folder.")
        return False

    log(f"➡️ Setting Steam launch options for AppID {APPID}: {LAUNCH_OPTION}")
    if not set_launch_options(APPID, LAUNCH_OPTION, log):
        return False

    log("✅ Fast Download 1GB tweak applied successfully.")
    log("ℹ️ If Steam is currently running, restart it for the change to take effect.")
    return True
