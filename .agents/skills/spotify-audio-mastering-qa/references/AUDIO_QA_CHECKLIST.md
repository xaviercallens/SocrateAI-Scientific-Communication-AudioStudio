# Spotify Audio QA Checklist & Remediation Matrix

## 1. Extract 20–22 s Mono 16 kHz QA Clips

```bash
ffmpeg -y -v error -ss 0 -t 22 -i Spotify_Master_Ep00.mp3 -ac 1 -ar 16000 _tmp/qa_ep00_open.wav
ffmpeg -y -v error -ss 00:03:45 -t 22 -i Spotify_Master_Ep02.mp3 -ac 1 -ar 16000 _tmp/qa_ep02_mid.wav
ffmpeg -y -v error -sseof -22 -i Spotify_Master_Ep06.mp3 -ac 1 -ar 16000 _tmp/qa_ep06_end.wav
```

## 2. Inspect EBU R128 & Tail Silence with FFmpeg

```bash
ffmpeg -hide_banner -i master.mp3 -af loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json -f null -
ffmpeg -hide_banner -sseof -0.5 -i master.mp3 -af volumedetect -f null -
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height -of json master.mp3
```

## 3. Remediation Matrix

| Symptom | Root Cause | Exact Fix |
|---|---|---|
| Truncation or spoken loop | Input > 75 words | Split at midpoint; enforce `SPW_BOUNDS` + `48 s` cap |
| Literal *"short pause"* spoken | Pseudo-SSML tag left in text | Remove tags; mix deterministic silence buffers |
| Abrupt end or hum | Fade missing or after `loudnorm` | `4.8 s` log fade + `0.8 s` pure silence *before* 2-pass `loudnorm` |
| Lyria HTTP 400 `recitation` | Artist/brand name in prompt | Use purely descriptive musical prompt; run `mixshl validate-prompts` |
| Mispronounced name/number | Ambiguous spelling or digits | Delete single cached WAV, spell phonetically, re-render & re-listen |
| NumPy broadcast crash | Shadowed fade-window name | Separate `win_fade`/`env` from `rn1`/`rn2` |
