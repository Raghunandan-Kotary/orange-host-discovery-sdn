#!/usr/bin/env python3
"""Render text artifacts as screenshot-style PNG images."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


REPO_ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_DIR = REPO_ROOT / "docs" / "artifacts"
SCREENSHOT_DIR = REPO_ROOT / "docs" / "screenshots"
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "C:/Windows/Fonts/consola.ttf",
]


def load_font(size: int = 20):
    for candidate in FONT_CANDIDATES:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def render_text_file(source: Path, target: Path, title: str) -> None:
    text = source.read_text(encoding="utf-8").replace("\t", "    ").strip()
    lines = [title, ""] + (text.splitlines() or ["(empty)"])

    font = load_font()
    sample_image = Image.new("RGB", (100, 100))
    sample_draw = ImageDraw.Draw(sample_image)

    max_width = 0
    line_height = 0
    for line in lines:
        bbox = sample_draw.textbbox((0, 0), line, font=font)
        max_width = max(max_width, bbox[2] - bbox[0])
        line_height = max(line_height, bbox[3] - bbox[1])

    padding_x = 28
    padding_y = 24
    width = max_width + padding_x * 2
    height = (line_height + 8) * len(lines) + padding_y * 2

    image = Image.new("RGB", (width, height), "#111827")
    draw = ImageDraw.Draw(image)
    y = padding_y
    for index, line in enumerate(lines):
        color = "#93c5fd" if index == 0 else "#e5e7eb"
        draw.text((padding_x, y), line, font=font, fill=color)
        y += line_height + 8

    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    image.save(target)


def main() -> None:
    render_plan = [
        ("01_pox_controller_start.txt", "01_pox_controller_start.png", "POX Controller Startup"),
        ("02_mininet_topology_net.txt", "02_mininet_topology_net.png", "Mininet Topology"),
        ("03_h1_h2_ping.txt", "03_h1_h2_ping.png", "Scenario 1: h1 ping h2"),
        ("04_h1_h2_iperf.txt", "04_h1_h2_iperf.png", "Scenario 1: h1 iperf h2"),
        ("05_flow_table_after_h1_h2.txt", "05_flow_table_after_h1_h2.png", "Flow Table After h1-h2"),
        ("06_h3_host_join_log.txt", "06_h3_host_join_log.png", "h3 Host Join Log"),
        ("07_host_database_snapshot.txt", "07_host_database_snapshot.png", "Host Database Snapshot"),
        ("08_h3_h1_ping_or_iperf.txt", "08_h3_h1_ping_or_iperf.png", "Scenario 2: h3 to h1"),
        ("09_flow_table_after_h3.txt", "09_flow_table_after_h3.png", "Flow Table After h3"),
    ]

    for source_name, target_name, title in render_plan:
        render_text_file(ARTIFACT_DIR / source_name, SCREENSHOT_DIR / target_name, title)


if __name__ == "__main__":
    main()
