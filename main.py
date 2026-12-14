#!/usr/bin/env python3
"""Lock the Character, Lock the Look — reusable AI-video consistency formula.

Writes the entry to $MAKEFUN_OUTPUT_DIR/entry.txt (default /output) and
verifies it by reading it back: exact content, 1-1000 characters, all five
section headers, and the reusable template slots.
"""

import os
import sys
from pathlib import Path

ENTRY = """LOCK (beats TEMPLATE): Reference sheet (front/side/back, 6 expressions, 4 poses). Anchors verbatim in every prompt: [name, face, hair, outfit, palette hex, proportions]. Same seed + reference/LoRA every shot (no LoRA: reference weight 0.7–0.9); wardrobe, props, background, aspect fixed unless script changes them; last frame of shot N = first of N+1, after 3-frame identity check vs sheet.
VOICE: One profile [age, accent, pitch, pace]; dialogue timed to mouth shapes, lip-sync within 2 frames; ambience bed, music/SFX cued to action, never over dialogue.
FINISH: Upscale 2x, interpolate 24fps; re-roll flicker/drift/extra fingers; export 1080x1920, H.264 CRF 16, AAC 48kHz, Rec.709.
TEMPLATE: "[ANCHORS] + [ACTION] in [SETTING], [CAMERA: shot, move, seconds], [LIGHTING], [STYLE]; negative: morphing face, outfit change, extra limbs, camera jump, watermark."
FIX: face drifts → weight up; outfit shifts → repeat outfit anchor; voice changes → same TTS voice+seed; lips slip → re-time dialogue."""

HEADERS = ("LOCK", "VOICE", "FINISH", "TEMPLATE", "FIX")
SLOTS = ("[ANCHORS]", "[ACTION]", "[SETTING]", "[CAMERA")


def main() -> int:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    entry_path = output_dir / "entry.txt"
    entry_path.write_text(ENTRY, encoding="utf-8")

    written = entry_path.read_text(encoding="utf-8")
    errors = []
    if written != ENTRY:
        errors.append("entry.txt content does not match the entry exactly")
    if not 1 <= len(written) <= 1000:
        errors.append(f"entry length {len(written)} is outside 1-1000 characters")
    lines = written.splitlines()
    if len(lines) != 5:
        errors.append(f"entry has {len(lines)} lines, expected 5")
    for header in HEADERS:
        if not any(line.startswith(header) for line in lines):
            errors.append(f"missing section header: {header}")
    found_order = [line.split(":", 1)[0].split(" ", 1)[0] for line in lines]
    if found_order != list(HEADERS):
        errors.append(f"section order {found_order} does not match {list(HEADERS)}")
    for slot in SLOTS:
        if slot not in written:
            errors.append(f"missing template slot: {slot}")

    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print(f"OK: wrote {entry_path} ({len(written)} characters, 5 sections)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
