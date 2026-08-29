# services/steam.py
# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import logging
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger("services.steam")

def _get_registry_value(root, path: str, name: str) -> Optional[str]:
    """Read REG_SZ from Windows registry."""
    if os.name != "nt":
        return None
    try:
        import winreg  # type: ignore
        key = winreg.OpenKey(root, path)
        val, _ = winreg.QueryValueEx(key, name)
        winreg.CloseKey(key)
        return val
    except Exception:
        return None

def find_steam_base_paths() -> List[Path]:
    """
    Discover Steam base installations via registry and common locations.
    Returns unique existing Paths.
    """
    logger.debug("find_steam_base_paths()")
    paths: List[Path] = []

    if os.name == "nt":
        try:
            import winreg  # type: ignore
            sp = _get_registry_value(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath")
            if sp:
                p = Path(sp)
                if p.exists():
                    paths.append(p)
                    logger.debug("SteamPath registry: %s", p)
        except Exception:
            logger.exception("Registry lookup for SteamPath failed")

    # Heuristics
    for p in [
        Path(r"C:\Program Files (x86)\Steam"),
        Path(r"C:\Program Files\Steam"),
        Path(r"D:\SteamLibrary"),
        Path(r"E:\SteamLibrary"),
    ]:
        try:
            if p.exists():
                paths.append(p)
                logger.debug("Heuristic path: %s", p)
        except Exception:
            pass

    # De-dup by resolved string
    uniq: List[Path] = []
    seen = set()
    for p in paths:
        try:
            key = str(p.resolve())
        except Exception:
            key = str(p)
        if key not in seen:
            uniq.append(p)
            seen.add(key)
    logger.debug("find_steam_base_paths() -> %d", len(uniq))
    return uniq

def parse_libraryfolders_vdf(vdf_path: Path) -> List[Path]:
    """
    Very small parser: extracts library 'path' entries from libraryfolders.vdf.
    """
    logger.debug("parse_libraryfolders_vdf(%s)", vdf_path)
    libs: List[Path] = []
    try:
        text = vdf_path.read_text(encoding="utf-8", errors="ignore")
        # Matches: "N" { ... "path" "X:\SteamLibrary" ... }
        pattern = r'"\d+"\s*{\s*[^}]*?"path"\s*"([^"]+)"'
        matches = list(re.finditer(pattern, text, re.IGNORECASE | re.DOTALL))
        for m in matches:
            path = m.group(1).replace("\\\\", "\\")
            p = Path(path)
            try:
                if p.exists():
                    libs.append(p)
                    logger.debug("VDF library path: %s", p)
            except Exception:
                pass
    except re.error:
        logger.exception("Regex error while parsing %s", vdf_path)
    except Exception:
        logger.exception("Failed to parse %s", vdf_path)
    return libs

def find_steam_common_dirs() -> List[Path]:
    """
    Returns candidate '<library>/steamapps/common' directories from all known libraries.
    """
    commons: List[Path] = []
    try:
        bases = find_steam_base_paths()
        for base in bases:
            sa = base / "steamapps"
            if sa.exists():
                commons.append(sa / "common")
            vdf = sa / "libraryfolders.vdf"
            if vdf.exists():
                for lib in parse_libraryfolders_vdf(vdf):
                    sa2 = lib / "steamapps"
                    if sa2.exists():
                        commons.append(sa2 / "common")
    except Exception:
        logger.exception("find_steam_common_dirs() unexpected error")

    # unique + existing
    uniq: List[Path] = []
    seen = set()
    for c in commons:
        try:
            if c.exists():
                key = str(c.resolve())
            else:
                continue
        except Exception:
            key = str(c)
        if key not in seen:
            uniq.append(c)
            seen.add(key)
    logger.debug("find_steam_common_dirs() -> %d", len(uniq))
    return uniq

def auto_detect_game_dir(game_folder_name: str) -> Optional[Path]:
    """Try to locate '<library>/steamapps/common/<game_folder_name>'."""
    try:
        for common in find_steam_common_dirs():
            candidate = common / game_folder_name
            if candidate.exists() and candidate.is_dir():
                return candidate
    except Exception:
        logger.exception("auto_detect_game_dir(%r) failed", game_folder_name)
    return None

def get_steam_install_path():
    if os.name != "nt":
        return None
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam")
        return winreg.QueryValueEx(key, "InstallPath")[0]
    except:
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam")
            return winreg.QueryValueEx(key, "InstallPath")[0]
        except:
            return None


def get_steam_config_dir() -> Optional[Path]:
    """Return <SteamInstall>/config as a Path, or None."""
    steam_path = get_steam_install_path()
    if not steam_path:
        return None
    cfg = Path(steam_path) / "config"
    return cfg if cfg.exists() else None


def get_active_steamid64() -> Optional[str]:
    """
    Read config/loginusers.vdf and return the SteamID64 of whichever
    account has "MostRecent" "1" (i.e. the account currently signed
    into the Steam client on this PC).
    """
    cfg = get_steam_config_dir()
    if not cfg:
        return None
    loginusers = cfg / "loginusers.vdf"
    if not loginusers.exists():
        return None

    try:
        text = loginusers.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        logger.exception("Failed to read loginusers.vdf")
        return None

    # Blocks look like:  "76561198000000000" { ... "MostRecent" "1" ... }
    for m in re.finditer(r'"(\d{17})"\s*\{', text):
        start = text.index("{", m.start())
        depth = 0
        end = -1
        for i in range(start, len(text)):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    end = i
                    break
        if end == -1:
            continue
        block = text[start:end]
        if re.search(r'"MostRecent"\s*"1"', block, re.IGNORECASE):
            return m.group(1)

    return None


def get_localconfig_paths() -> List[Path]:
    """
    Return every userdata/<id>/config/localconfig.vdf found on this PC,
    with the active (MostRecent) user's file listed first if found.
    """
    cfg_dir = get_steam_config_dir()
    if not cfg_dir:
        return []
    steam_root = cfg_dir.parent
    userdata = steam_root / "userdata"
    if not userdata.exists():
        return []

    found: List[Path] = []
    for entry in userdata.iterdir():
        lc = entry / "config" / "localconfig.vdf"
        if lc.exists():
            found.append(lc)

    active_id = get_active_steamid64()
    if active_id:
        found.sort(key=lambda p: 0 if p.parent.parent.name == active_id else 1)

    return found


def _find_appid_block(text: str, appid: str):
    """Locate the '"<appid>" { ... }' block (returns open/close brace indices)."""
    m = re.search(r'"%s"\s*\r?\n?\s*\{' % re.escape(str(appid)), text)
    if not m:
        return None
    open_idx = text.index("{", m.start())
    depth = 0
    for i in range(open_idx, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return open_idx, i
    return None


def set_launch_options(appid: str, options: str, log) -> bool:
    """
    Write `options` into Steam's "LaunchOptions" field for `appid` in
    localconfig.vdf, the same field as Properties > Launch Options in
    the Steam client. Steam must be closed for this to stick, otherwise
    it will overwrite the file with its in-memory copy on next exit.
    """
    paths = get_localconfig_paths()
    if not paths:
        log("❌ Could not locate Steam's localconfig.vdf.")
        return False

    for lc_path in paths:
        try:
            text = lc_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            log(f"⚠️ Could not read {lc_path}: {e}")
            continue

        block = _find_appid_block(text, appid)
        if not block:
            # AppID not present in this user's config - try the next one.
            continue

        open_idx, close_idx = block
        inner = text[open_idx + 1:close_idx]

        lo_pattern = re.compile(r'("LaunchOptions"\s*")([^"]*)(")', re.IGNORECASE)
        if lo_pattern.search(inner):
            if options in lo_pattern.search(inner).group(2):
                new_inner = inner  # already set, nothing to change
            else:
                new_inner = lo_pattern.sub(
                    lambda mo: f'{mo.group(1)}{(mo.group(2) + " " + options).strip()}{mo.group(3)}',
                    inner, count=1
                )
        else:
            new_inner = f'\n\t\t\t\t"LaunchOptions"\t\t"{options}"\n' + inner

        if new_inner == inner:
            log(f"⚠️ Launch options already set for AppID {appid} (skipped).")
            return True

        new_text = text[:open_idx + 1] + new_inner + text[close_idx:]

        try:
            backup = lc_path.with_suffix(".vdf.bak")
            if not backup.exists():
                backup.write_text(text, encoding="utf-8")
            lc_path.write_text(new_text, encoding="utf-8")
            log(f"✅ Set Steam launch options for AppID {appid}: {options}")
            return True
        except Exception as e:
            log(f"⚠️ Could not write {lc_path}: {e}")
            return False

    log(f"❌ AppID {appid} not found in any localconfig.vdf (launch the game once via Steam first).")
    return False


def get_steam_libraries():
    paths = []

    steam_path = get_steam_install_path()
    if not steam_path:
        return paths

    paths.append(steam_path)

    vdf_path = os.path.join(steam_path, "steamapps", "libraryfolders.vdf")

    if not os.path.exists(vdf_path):
        return paths

    try:
        with open(vdf_path, "r", encoding="utf-8") as f:
            for line in f:
                if "path" in line:
                    parts = line.split('"')
                    for part in parts:
                        if ":\\" in part:
                            paths.append(part.replace("\\\\", "\\"))
    except:
        pass

    return list(set(paths))
