# ui/cards.py
# -*- coding: utf-8 -*-
"""Reusable 'concept art' style info cards used across the patcher UI.

These replace the old plain QTextEdit description boxes with styled
QFrame cards (icon + title + rich-text body), matching the dashboard-style
mockups. Built from native widgets rather than static images so text stays
crisp, wraps correctly, and can be edited without re-exporting an image.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QScrollArea,
    QWidget,
)

CARD_BG = "#17122b"
SECTION_BG = "#0f0c1f"
CARD_BORDER = "#3a2f5c"
ICON_BG = "#1f2a1f"
ICON_BORDER = "#2fae60"
ICON_FG = "#4ee08a"
TITLE_FG = "#ffd24d"
BODY_FG = "#cfcbe0"
SUBTITLE_FG = "#a9a4d1"
ACCENT_GREEN = "#4ee08a"


def make_scrollable(widget):
    """Wrap a widget in a borderless, transparent QScrollArea (mirrors the
    scrolling behaviour the old QTextEdit boxes had)."""
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.NoFrame)
    area.setStyleSheet("QScrollArea { background: transparent; border: none; }")
    widget.setStyleSheet(widget.styleSheet() + " background: transparent;")
    area.setWidget(widget)
    return area


def make_info_card(title, icon, body_html, parent=None):
    """Icon + title header, rich-text body card."""
    card = QFrame(parent)
    card.setObjectName("infoCard")
    card.setStyleSheet(f"""
        QFrame#infoCard {{
            background-color: {CARD_BG};
            border: 1px solid {CARD_BORDER};
            border-radius: 10px;
        }}
    """)
    layout = QVBoxLayout(card)
    layout.setContentsMargins(16, 14, 16, 14)
    layout.setSpacing(8)

    if title or icon:
        header = QHBoxLayout()
        header.setSpacing(8)

        if icon:
            icon_label = QLabel(icon)
            icon_label.setFixedSize(26, 26)
            icon_label.setAlignment(Qt.AlignCenter)
            icon_label.setStyleSheet(f"""
                background-color: {ICON_BG};
                border: 1px solid {ICON_BORDER};
                border-radius: 13px;
                color: {ICON_FG};
                font-size: 13px;
            """)
            header.addWidget(icon_label)

        if title:
            title_label = QLabel(title)
            title_label.setStyleSheet(
                f"color:{TITLE_FG}; font-size:14px; font-weight:bold; background: transparent;"
            )
            header.addWidget(title_label)

        header.addStretch(1)
        layout.addLayout(header)

    body_label = QLabel()
    body_label.setTextFormat(Qt.RichText)
    body_label.setWordWrap(True)
    body_label.setOpenExternalLinks(True)
    body_label.setText(body_html)
    body_label.setStyleSheet(f"color:{BODY_FG}; font-size:12px; background: transparent;")
    layout.addWidget(body_label)

    return card


def make_pill(text, fg=ACCENT_GREEN, border=None):
    border = border or fg
    pill = QLabel(text)
    pill.setAlignment(Qt.AlignCenter)
    pill.setStyleSheet(f"""
        color: {fg};
        background-color: {CARD_BG};
        border: 1px solid {border};
        border-radius: 12px;
        padding: 5px 14px;
        font-size: 11px;
        font-weight: bold;
    """)
    return pill


WARNING_BG = "#2b1f10"
WARNING_BORDER = "#e0a13c"
WARNING_FG = "#ffcf7a"


def make_warning_card(text, icon="⚠"):
    """Compact eye-catching warning banner (amber), used to flag a
    precondition right above an action button — e.g. 'close Steam first'."""
    card = QFrame()
    card.setObjectName("warningCard")
    card.setStyleSheet(f"""
        QFrame#warningCard {{
            background-color: {WARNING_BG};
            border: 1px solid {WARNING_BORDER};
            border-radius: 8px;
        }}
    """)
    layout = QHBoxLayout(card)
    layout.setContentsMargins(12, 8, 12, 8)
    layout.setSpacing(10)

    icon_label = QLabel(icon)
    icon_label.setFixedWidth(20)
    icon_label.setAlignment(Qt.AlignCenter)
    icon_label.setStyleSheet(f"font-size:16px; background:transparent; color:{WARNING_FG};")
    layout.addWidget(icon_label)

    text_label = QLabel(text)
    text_label.setWordWrap(True)
    text_label.setStyleSheet(
        f"color:{WARNING_FG}; font-size:12px; font-weight:bold; background:transparent;"
    )
    layout.addWidget(text_label, 1)

    return card


def make_technical_note_card():
    """'Technical note: 32-bit vs 64-bit' card shown on the main page,
    next to the X64 fix button."""
    body_html = (
        'Make usage of the <span style="color:#4ee08a; text-decoration:underline;">'
        'x64 bit version architecture of INSURGENCY</span> (default is 32-bit), which crashes '
        'on specific custom maps due to an ancient Source engine problem called an '
        '<b style="color:#ffd24d;">Engine Hunk Overflow</b>.<br><br>'
        'Due to differences in memory limits between the 32-bit and 64-bit versions, this '
        'issue is practically only seen in the 32-bit game client or server. Thus, it\'s '
        'recommended to use the 64-bit game client or add '
        '<code style="color:#4ee08a;">+r_hunkalloclightmaps 0</code> to your game launch '
        'options.<br><br>'
        'The same issue has been reported for DOI and has been fixed by Saber/NWI: '
        '<span style="color:#4ee08a; text-decoration:underline;">SteamDB change history</span>.'
    )
    return make_info_card("Technical note: 32-bit vs 64-bit", "⚙", body_html)


def make_synopsis_section():
    """'SERVER SPAM EXPLAINED / Synopsis' dashboard shown on the blocker page."""
    section = QFrame()
    section.setObjectName("synopsisSection")
    section.setStyleSheet(f"""
        QFrame#synopsisSection {{
            background-color: {SECTION_BG};
            border: 1px solid {CARD_BORDER};
            border-radius: 10px;
        }}
    """)
    layout = QVBoxLayout(section)
    layout.setContentsMargins(18, 16, 18, 16)
    layout.setSpacing(10)

    badge_row = QHBoxLayout()
    badge_row.addStretch(1)
    badge_row.addWidget(make_pill("⚠ SERVER SPAM EXPLAINED"))
    badge_row.addStretch(1)
    layout.addLayout(badge_row)

    title = QLabel("Synopsis")
    title.setAlignment(Qt.AlignCenter)
    title.setStyleSheet(f"color:{TITLE_FG}; font-size:20px; font-weight:bold; background:transparent;")
    layout.addWidget(title)

    subtitle = QLabel(
        "Automatically block fake servers in the Windows Firewall — here's how the "
        "Fastpath-style spam works, and why blocking it outright is the only real fix."
    )
    subtitle.setAlignment(Qt.AlignCenter)
    subtitle.setWordWrap(True)
    subtitle.setStyleSheet(f"color:{SUBTITLE_FG}; font-size:12px; background:transparent;")
    layout.addWidget(subtitle)

    grid = QGridLayout()
    grid.setSpacing(12)
    cards = [
        ("What's happening", "📋",
         "If you're playing a Source engine game infected by these fake servers, your server "
         "list fills with spammed entries that end up putting you on a different server than "
         "the one you meant to join. At the time of writing, the Fastpath community is the "
         "primary abuser of this method."),
        ("Why it keeps trapping you", "🔁",
         "You can still join other servers after landing on one of these — but because of the "
         "sheer number they spam, and their trick of using joining players to fake a high "
         "player count for a long time, it's easy to get pulled right back in."),
        ("Your Steam info gets used", "🔒",
         "One of the most important reasons to block these servers outright: joining them lets "
         "the operators use your Steam information to fuel their spamming method. They capture "
         "your Steam details, including the unique authentication used to join, and — unlike "
         "legitimate servers — they don't remove it when you leave. Instead your info and "
         "nickname get put on all their other fake servers for as long as it stays valid."),
        ("Faked everything", "🚫",
         "This pushes the fake servers high up the list and makes them hard to avoid, since "
         "they can spam as many as they want. On top of that they fake map names, server names "
         "(including names of servers you actually like), player counts, and even ping — "
         "though the ping is only faked in-game, not on the server list."),
    ]
    for i, (title_text, icon, body) in enumerate(cards):
        grid.addWidget(make_info_card(title_text, icon, body), i // 2, i % 2)
    layout.addLayout(grid)

    note = make_info_card(
        "",
        "🕒",
        "During the hours when fewer players are online, the effect is amplified — it becomes "
        "harder for Steam's servers to tell which listings actually have legitimate players. "
        "And because the operators constantly rotate their details and the ports the servers "
        "run on, blocking them with the in-game blocking buttons is nearly impossible.",
    )
    layout.addWidget(note)

    banner_row = QHBoxLayout()
    banner_row.addStretch(1)
    banner_row.addWidget(make_pill("🛡  This is the method that actually blocks the spam for good."))
    banner_row.addStretch(1)
    layout.addLayout(banner_row)

    return section
