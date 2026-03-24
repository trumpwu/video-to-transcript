#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
from pathlib import Path
from typing import Iterable

from faster_whisper import WhisperModel

VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Batch transcribe videos and generate meeting notes."
    )
    parser.add_argument(
        "--input-dir",
        default="input_videos",
        help="Input videos directory.",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Output files directory.",
    )
    parser.add_argument(
        "--model",
        default="distil-large-v3",
        choices=["distil-large-v3", "large-v3"],
        help="Whisper model (default: fast).",
    )
    parser.add_argument(
        "--language",
        default="auto",
        help="Language code: auto/zh/en/ja/ko.",
    )
    parser.add_argument(
        "--beam-size",
        type=int,
        default=1,
        help="Beam size for decoding.",
    )
    return parser.parse_args()


def format_timestamp(sec: float) -> str:
    ms = int(round(sec * 1000))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def find_videos(input_dir: Path) -> list[Path]:
    return sorted(
        p
        for p in input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS
    )


def get_duration_seconds(video_path: Path) -> float | None:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=nw=1:nk=1",
        str(video_path),
    ]
    try:
        out = subprocess.check_output(cmd, text=True).strip()
        return float(out)
    except Exception:
        return None


def duration_str(seconds: float | None) -> str:
    if seconds is None:
        return "unknown"
    sec = int(round(seconds))
    return str(dt.timedelta(seconds=sec))


def split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?。！？])\s+", cleaned)
    return [p.strip() for p in parts if p.strip()]


def pick_action_items(sentences: Iterable[str]) -> list[str]:
    patterns = (
        "need to",
        "should",
        "must",
        "next step",
        "follow up",
        "action",
        "deadline",
        "todo",
        "請",
        "需要",
        "應該",
        "下週",
        "截止",
    )
    results: list[str] = []
    for sentence in sentences:
        lowered = sentence.lower()
        if any(k in lowered for k in patterns[:8]) or any(k in sentence for k in patterns[8:]):
            results.append(sentence)
        if len(results) >= 8:
            break
    return results


def pick_decisions(sentences: Iterable[str]) -> list[str]:
    keys = (
        "decide",
        "decided",
        "decision",
        "agreed",
        "approve",
        "resolution",
        "結論",
        "決定",
        "同意",
        "通過",
    )
    found: list[str] = []
    for sentence in sentences:
        lowered = sentence.lower()
        if any(k in lowered for k in keys[:6]) or any(k in sentence for k in keys[6:]):
            found.append(sentence)
        if len(found) >= 6:
            break
    return found


def write_meeting_notes(
    meeting_path: Path,
    title: str,
    transcript_text: str,
    detected_language: str,
    duration_seconds: float | None,
) -> None:
    sentences = split_sentences(transcript_text)
    summary = sentences[:5] if sentences else ["No transcript content."]
    discussions = sentences[5:20] if len(sentences) > 5 else []
    decisions = pick_decisions(sentences)
    action_items = pick_action_items(sentences)

    generated_at = dt.datetime.now().isoformat(timespec="seconds")
    lines: list[str] = []
    lines.append(f"# Meeting Notes - {title}")
    lines.append("")
    lines.append("## Metadata")
    lines.append(f"- Generated at: {generated_at}")
    lines.append(f"- Detected language: `{detected_language}`")
    lines.append(f"- Video duration: `{duration_str(duration_seconds)}`")
    lines.append("")
    lines.append("## Executive Summary")
    for item in summary:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Key Discussion Points")
    if discussions:
        for item in discussions[:12]:
            lines.append(f"- {item}")
    else:
        lines.append("- N/A")
    lines.append("")
    lines.append("## Decisions Made")
    if decisions:
        for item in decisions:
            lines.append(f"- {item}")
    else:
        lines.append("- No explicit decisions detected. Please review transcript.")
    lines.append("")
    lines.append("## Action Items")
    if action_items:
        for idx, item in enumerate(action_items, start=1):
            lines.append(f"- [ ] A{idx}: {item} (owner: TBD, due: TBD, status: open)")
    else:
        lines.append("- [ ] No explicit action items detected (owner: TBD, due: TBD, status: open)")
    lines.append("")
    lines.append("## Open Questions / Follow-ups")
    lines.append("- Add any unresolved questions after reviewing the transcript.")
    lines.append("")

    meeting_path.write_text("\n".join(lines), encoding="utf-8")


def transcribe_single_video(
    model: WhisperModel,
    video_path: Path,
    output_dir: Path,
    language: str,
    beam_size: int,
) -> None:
    language_opt = None if language == "auto" else language
    base = video_path.stem
    srt_path = output_dir / f"{base}.srt"
    txt_path = output_dir / f"{base}.txt"
    meeting_path = output_dir / f"{base}.meeting.md"

    print(f"\n[INFO] Processing: {video_path.name}")
    segments, info = model.transcribe(
        str(video_path),
        language=language_opt,
        vad_filter=True,
        beam_size=max(1, beam_size),
        best_of=max(1, beam_size),
    )

    count = 0
    transcript_lines: list[str] = []
    with srt_path.open("w", encoding="utf-8") as srt_f:
        for seg in segments:
            text = seg.text.strip()
            if not text:
                continue
            count += 1
            srt_f.write(f"{count}\n")
            srt_f.write(f"{format_timestamp(seg.start)} --> {format_timestamp(seg.end)}\n")
            srt_f.write(text + "\n\n")
            transcript_lines.append(text)
            if count % 200 == 0:
                print(f"[INFO] {video_path.name}: processed_segments={count}")

    transcript_text = "\n".join(transcript_lines)
    txt_path.write_text(transcript_text + ("\n" if transcript_text else ""), encoding="utf-8")
    write_meeting_notes(
        meeting_path=meeting_path,
        title=base,
        transcript_text=transcript_text,
        detected_language=info.language,
        duration_seconds=get_duration_seconds(video_path),
    )

    print(f"[DONE] Segments: {count}")
    print(f"[DONE] Language: {info.language} (p={info.language_probability:.4f})")
    print(f"[DONE] Wrote: {srt_path}")
    print(f"[DONE] Wrote: {txt_path}")
    print(f"[DONE] Wrote: {meeting_path}")


def main() -> int:
    args = parse_args()
    input_dir = Path(args.input_dir).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    if not input_dir.exists():
        print(f"[ERROR] Input directory not found: {input_dir}")
        return 1

    videos = find_videos(input_dir)
    if not videos:
        print(f"[ERROR] No videos found in {input_dir}")
        print("[INFO] Supported extensions: .mp4 .mov .m4v .mkv .avi .webm")
        return 1

    print(f"[INFO] Model: {args.model}")
    print(f"[INFO] Language: {args.language}")
    print(f"[INFO] Input videos: {len(videos)}")

    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    for video in videos:
        transcribe_single_video(
            model=model,
            video_path=video,
            output_dir=output_dir,
            language=args.language,
            beam_size=args.beam_size,
        )

    print("\n[ALL DONE] Batch complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
