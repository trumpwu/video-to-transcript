# Video-to-Transcript

Portable batch transcription project for meeting recordings.
Drop videos into `input_videos/`, run one file, and get:

- Subtitle file (`.srt`)
- Transcript file (`.txt`)
- Meeting notes (`.meeting.md`)

Supports multilingual transcription with Whisper models, including:
Traditional Chinese, English, Japanese, and Korean.

## Project Structure

- `input_videos/`: place source videos here
- `outputs/`: generated `.srt`, `.txt`, `.meeting.md`
- `scripts/transcribe_and_notes.py`: core pipeline
- `run.command`: macOS double-click runner
- `run_windows.bat`: Windows double-click runner
- `setup_windows.bat`: Windows dependency setup helper

## Requirements

- Python 3.11+
- `ffmpeg` / `ffprobe` installed and available in PATH
  - macOS: `brew install ffmpeg`
  - Windows: install ffmpeg and add it to PATH

## Quick Start (macOS)

1. Put videos into `input_videos/`.
2. Double-click `run.command`.
3. Wait for processing to finish.
4. Check files in `outputs/`.

## Quick Start (Windows)

1. Put videos into `input_videos/`.
2. Double-click `run_windows.bat`.
3. Wait for processing to finish.
4. Check files in `outputs/`.

## Model Options

This project uses `large-v3` as the only built-in model by default for best multilingual accuracy.

## Language Options

Default is automatic detection:

- `LANGUAGE=auto` (recommended)
- or force language code: `zh`, `en`, `ja`, `ko`

macOS example:

```bash
LANGUAGE=zh ./run.command
```

Windows PowerShell example:

```powershell
$env:LANGUAGE="ja"; .\run_windows.bat
```

## Output Details

For each video `example.mov`, files are generated in `outputs/`:

- `example.srt`
- `example.txt`
- `example.meeting.md`

Meeting notes are generated offline with rule-based extraction:

- Executive summary
- Key discussion points
- Decisions made
- Action items
- Open follow-ups

## Limitations

- CPU transcription can be slow for long videos.
- First run of each model downloads files from Hugging Face.
- Quality depends on audio clarity, accents, and overlapping speakers.
- Speaker diarization (who said what) is not enabled by default.
- Meeting notes are rule-based; they are useful as a draft and may need editing.

## Current Status and Roadmap

Current implementation status:

- Batch transcription pipeline is implemented (`.srt`, `.txt`, `.meeting.md`).
- Language auto-detection and manual language override are implemented.
- Meeting notes are generated with offline rule-based extraction.

Planned improvements:

- Add speaker diarization support (identify who said what).
- Improve action item extraction (auto owner/due date/status suggestions).
- Add acceleration options (GPU/MPS where available).
- Expand model choices for different speed/quality trade-offs.
- Add explicit progress checklist for easier project tracking.

## Troubleshooting

- `python3 not found`:
  - Install Python 3.11+ and re-run.
- `ffprobe not found`:
  - Install ffmpeg and ensure PATH is configured.
- No output files:
  - Confirm source videos are in `input_videos/`.
  - Confirm extension is one of `.mp4 .mov .m4v .mkv .avi .webm`.
- Slow speed:
  - Keep default model `large-v3`.
  - Run on shorter clips first to verify setup.
