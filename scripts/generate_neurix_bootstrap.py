#!/usr/bin/env python3
"""Generate a small, entirely synthetic Neurix UI warm-up dataset.

No real desktop is captured and no user data is read. This is only a smoke-test
dataset for the model/training pipeline, not a general desktop-control corpus.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIZE = 224


def font(size: int):
    for candidate in ("DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            pass
    return ImageFont.load_default()


def make_screen(path: Path, title: str, subtitle: str, cards: list[tuple[str, str]], accent=(76, 95, 190)):
    image = Image.new("RGB", (SIZE, SIZE), (242, 245, 251))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, SIZE, 30), fill=(31, 39, 62))
    draw.text((10, 8), "NEURIX DEMO", fill=(255, 255, 255), font=font(10))
    draw.ellipse((198, 10, 207, 19), fill=(90, 205, 145))
    draw.text((12, 42), title, fill=(28, 35, 54), font=font(15))
    draw.text((12, 62), subtitle, fill=(95, 105, 125), font=font(9))

    positions = [(12, 88), (116, 88), (12, 147), (116, 147)]
    for index, (label, detail) in enumerate(cards[:4]):
        x, y = positions[index]
        draw.rounded_rectangle((x, y, x + 96, y + 49), radius=7,
                               fill=(255, 255, 255), outline=(216, 222, 234), width=1)
        draw.rounded_rectangle((x + 7, y + 8, x + 25, y + 26), radius=4, fill=accent)
        draw.text((x + 32, y + 8), label, fill=(38, 45, 65), font=font(9))
        draw.text((x + 7, y + 33), detail, fill=(112, 121, 139), font=font(7))

    draw.rectangle((0, 211, SIZE, SIZE), fill=(31, 39, 62))
    draw.text((10, 216), "SIMULATED SCREEN • NO REAL DATA", fill=(230, 234, 243), font=font(7))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="model/data/bootstrap-traces.jsonl")
    args = parser.parse_args()
    output = Path(args.output)
    image_dir = output.parent / "bootstrap" / "screenshots"
    launcher = image_dir / "launcher.png"
    help_page = image_dir / "help-center.png"
    browser = image_dir / "browser-example.png"
    files = image_dir / "file-window.png"

    make_screen(launcher, "Workspace", "Choose an application to open",
                [("Notepad", "Text editor"), ("Calculator", "Math tools"),
                 ("Files", "File explorer"), ("Help", "Getting started")])
    make_screen(help_page, "Help Center", "Guides and frequently asked questions",
                [("Getting started", "Read the overview"), ("Shortcuts", "Keyboard help"),
                 ("Troubleshoot", "Common fixes"), ("Contact", "Support options")],
                accent=(58, 135, 170))
    make_screen(browser, "Example Domain", "This page is a safe browser demonstration",
                [("Overview", "Example text"), ("Learn more", "Documentation"),
                 ("Links", "Public examples"), ("Status", "Demo page")],
                accent=(67, 145, 105))
    make_screen(files, "File Explorer", "A simulated folder with sample documents",
                [("Notes.txt", "Text document"), ("Guide.pdf", "Sample guide"),
                 ("Images", "Demo folder"), ("Projects", "Demo folder")],
                accent=(158, 118, 63))

    rows = [
        {"instruction": "Open the calculator application shown on this launcher.",
         "response": '<tool_call>{"name":"computer_launch_app","arguments":{"app_id":"calculator"}}</tool_call>',
         "image": "bootstrap/screenshots/launcher.png"},
        {"instruction": "Launch the Notepad text editor from this workspace.",
         "response": '<tool_call>{"name":"computer_launch_app","arguments":{"app_id":"notepad"}}</tool_call>',
         "image": "bootstrap/screenshots/launcher.png"},
        {"instruction": "Open the file explorer application.",
         "response": '<tool_call>{"name":"computer_launch_app","arguments":{"app_id":"file_explorer"}}</tool_call>',
         "image": "bootstrap/screenshots/launcher.png"},
        {"instruction": "Which applications are available on this launcher?",
         "response": "The launcher shows Notepad, Calculator, File Explorer, and Help.",
         "image": "bootstrap/screenshots/launcher.png"},
        {"instruction": "Summarize the visible page title and purpose.",
         "response": "The Help Center page contains guides, keyboard shortcuts, troubleshooting, and support links.",
         "image": "bootstrap/screenshots/help-center.png"},
        {"instruction": "Is the visible page a help page?",
         "response": "Yes. The visible page is titled Help Center and shows support guides.",
         "image": "bootstrap/screenshots/help-center.png"},
        {"instruction": "Open the safe example website https://example.org in the browser.",
         "response": '<tool_call>{"name":"computer_open_url","arguments":{"url":"https://example.org"}}</tool_call>',
         "image": "bootstrap/screenshots/browser-example.png"},
        {"instruction": "Scroll down the current help page one step.",
         "response": '<tool_call>{"name":"computer_scroll","arguments":{"amount":-1}}</tool_call>',
         "image": "bootstrap/screenshots/help-center.png"},
        {"instruction": "What sample files and folders are visible?",
         "response": "The simulated File Explorer shows Notes.txt, Guide.pdf, Images, and Projects.",
         "image": "bootstrap/screenshots/file-window.png"},
        {"instruction": "Open the calculator. Do not click anything else.",
         "response": '<tool_call>{"name":"computer_launch_app","arguments":{"app_id":"calculator"}}</tool_call>',
         "image": "bootstrap/screenshots/launcher.png"},
        {"instruction": "Start the file explorer from the shown workspace.",
         "response": '<tool_call>{"name":"computer_launch_app","arguments":{"app_id":"file_explorer"}}</tool_call>',
         "image": "bootstrap/screenshots/launcher.png"},
        {"instruction": "Describe what is currently displayed in this browser window.",
         "response": "A simulated browser page titled Example Domain is open with overview, documentation, links, and status sections.",
         "image": "bootstrap/screenshots/browser-example.png"},
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Generated {len(rows)} synthetic UI examples at {output}")
    print("All screenshots are fabricated demo interfaces; no real desktop or personal data was captured.")


if __name__ == "__main__":
    main()
