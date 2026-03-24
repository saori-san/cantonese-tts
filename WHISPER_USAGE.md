# OpenAI Whisper API - Usage Guide

## Quick Start

```bash
# Basic transcription
scripts/transcribe.sh /path/to/audio.mp3
# Output: /path/to/audio.txt

# With options
scripts/transcribe.sh audio.ogg --language en --out result.txt

# JSON output (with timestamps)
scripts/transcribe.sh audio.m4a --json --out transcript.json
```

## Supported Formats
- mp3, mp4, mpeg, mpga, m4a, wav, webm, ogg

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `/v1/audio/transcriptions` | Speech-to-text |
| `/v1/audio/translations` | Translate to English |

## Options Reference

| Flag | Description | Example |
|------|-------------|---------|
| `--model` | Model to use | `whisper-1` (default) |
| `--out` | Output file path | `/tmp/output.txt` |
| `--language` | ISO language code | `en`, `zh`, `es` |
| `--prompt` | Prompt to guide style | "Speaker names: Alice, Bob" |
| `--json` | Output JSON with metadata | (flag) |

## Use Cases

### 1. Meeting Transcription
```bash
scripts/transcribe.sh meeting_recording.m4a \
  --prompt "Participants: Alice, Bob, Carol" \
  --out meeting_notes.txt
```

### 2. Podcast to Blog
```bash
scripts/transcribe.sh podcast.mp3 --json --out podcast.json
# Then process JSON to extract quotes, timestamps
```

### 3. Language Learning
```bash
# Get original + translation
scripts/transcribe.sh spanish_lesson.m4a --language es

# Translate to English
curl https://api.openai.com/v1/audio/translations \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -F "file=@spanish_lesson.m4a" \
  -F "model=whisper-1"
```

### 4. Video Subtitles
```bash
scripts/transcribe.sh video.mp4 --json --out subtitles.json
# Convert JSON to SRT format
```

## Cost

| Model | Price |
|-------|-------|
| whisper-1 | $0.006 / minute |

1 hour = $0.36

## Limitations

- 25 MB file size limit
- No speaker diarization (who spoke when)
- Best under 60 seconds per request
- May struggle with heavy accents

## Tips

### Prompting for Better Results
```bash
# Format hints
scripts/transcribe.sh audio.mp3 \
  --prompt "Transcribe this podcast episode. Terms: Kubernetes, Docker"

# Speaker names
scripts/transcribe.sh interview.m4a \
  --prompt "Interview between Peter (host) and Daniel (guest)"
```

### Post-Processing
```python
import json

with open('transcript.json') as f:
    data = json.load(f)

# Access segments with timestamps
for segment in data.get('segments', []):
    print(f"[{segment['start']:.2f}] {segment['text']}")
```

## Security

- API key stored in `~/.openclaw/openclaw.json`
- Files uploaded to OpenAI temporarily (retention policy applies)
- Don't transcribe sensitive/personal data

---
Last updated: Hour 202 | 2026-03-21
