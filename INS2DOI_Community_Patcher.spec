# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

project_root = os.path.dirname(os.path.abspath(SPECPATH))

# Collect all PySide6 submodules
hidden_pyside = collect_submodules('PySide6')

# Explicitly list all local packages so PyInstaller bundles them
local_hidden = [
    'ui',
    'ui.main_window',
    'ui.styles',
    'ui.pages',
    'ui.pages.main_page',
    'ui.pages.blocker_page',
    'services',
    'services.admin',
    'services.firewall',
    'services.resource_path',
    'services.steam',
    'services.x64fix',
    'services.doi_fastdownload',
    'services.zipops',
    'resources',
    'resources.texts',
    'resources.patch_payloads',
    'models',
    'models.games',
    'models.state',
    'workers',
    'workers.blocker_worker',
    'core',
    'core.errors',
    'core.logging_setup',
]

block_cipher = None

a = Analysis(
    ['app.py'],
    pathex=[project_root],
    binaries=[],
    datas=[
        ('INS2DOI Community Patcher.ico', '.'),
        ('resources', 'resources'),
        ('ui', 'ui'),
        ('services', 'services'),
        ('models', 'models'),
        ('workers', 'workers'),
        ('core', 'core'),
    ],
    hiddenimports=hidden_pyside + local_hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='INS2DOI_Community_Patcher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    windowed=True,
    icon='INS2DOI Community Patcher.ico',
)
