import os
from services.steam import get_steam_libraries
from services.firewall import _run_powershell  # reuse the silent PowerShell runner

CANDIDATE_FOLDERS = ["insurgency2", "insurgency"]

LAUNCH_OPTION = "+r_hunkalloclightmaps 0"
SHORTCUT_NAME = "insurgency_x32.exe - patched"


def _create_patched_shortcut(game_folder: str, exe32_backup_name: str, log) -> bool:
    """Create a Desktop shortcut to insurgency_x32.exe, named
    'insurgency_x32.exe - patched', with +r_hunkalloclightmaps 0 appended
    to the Target field (matches the concept screenshot)."""
    desktop = os.path.join(os.path.join(os.environ["USERPROFILE"]), "Desktop")
    shortcut_path = os.path.join(desktop, f"{SHORTCUT_NAME}.lnk")

    # Escape single quotes for safety (Steam paths shouldn't have them, but just in case)
    target = exe32_backup_name.replace("'", "''")
    start_in = game_folder.replace("'", "''")
    link = shortcut_path.replace("'", "''")

    ps = f"""
    $WshShell = New-Object -ComObject WScript.Shell
    $Shortcut = $WshShell.CreateShortcut('{link}')
    $Shortcut.TargetPath = '{target}'
    $Shortcut.Arguments = '{LAUNCH_OPTION}'
    $Shortcut.WorkingDirectory = '{start_in}'
    $Shortcut.Save()
    """
    result = _run_powershell(ps)

    if result.returncode != 0 or not os.path.exists(shortcut_path):
        log(f"❌ Could not create desktop shortcut: {result.stderr.strip()}")
        return False

    log(f"🖥️ Created desktop shortcut: {SHORTCUT_NAME}.lnk")
    log(f"   Target: insurgency_x32.exe {LAUNCH_OPTION}")
    return True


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

        _create_patched_shortcut(path, exe32_backup_name, log)

        log("✅ X64 fix applied successfully.")
        return True

    except Exception as e:
        log(f"❌ Error: {str(e)}")
        return False
