"""
UniEraX Creator Engine — SRT & Brand-Styled ASS Kinetic Subtitle Generator
Produces standards-compliant SRT and ASS (SubStation Alpha v4+) caption tracks
with BrandDNA typography/accent colors, safe-zone positioning, word karaoke tags,
and Windows-safe FFmpeg filter-script burn-in.
"""

from __future__ import annotations

import os
import tempfile
from typing import Any, Callable, Dict, List, Optional, Tuple

from engines.rendering.utils.ffmpeg_base import resolve_codec_profile, run_ffmpeg

CAPTION_PRESETS: Dict[str, Dict[str, Any]] = {
    "viral_karaoke": {
        "font_name": "Space Grotesk",
        "font_scale": 0.048,
        "bold": 1,
        "primary": "#FFFFFF",
        "secondary": "#FFCC00",
        "outline": "#111111",
        "back": "#80000000",
        "outline_px": 4,
        "shadow_px": 2,
        "uppercase": True,
    },
    "clean_minimal": {
        "font_name": "Inter",
        "font_scale": 0.038,
        "bold": 0,
        "primary": "#F8FAFC",
        "secondary": "#A18AFF",
        "outline": "#0F172A",
        "back": "#99000000",
        "outline_px": 2,
        "shadow_px": 1,
        "uppercase": False,
    },
    "editorial_serif": {
        "font_name": "Georgia",
        "font_scale": 0.042,
        "bold": 0,
        "primary": "#FAF7F2",
        "secondary": "#EAB308",
        "outline": "#1C1917",
        "back": "#70000000",
        "outline_px": 3,
        "shadow_px": 2,
        "uppercase": False,
    },
    "bold_social": {
        "font_name": "Plus Jakarta Sans",
        "font_scale": 0.052,
        "bold": 1,
        "primary": "#FFFFFF",
        "secondary": "#38BDF8",
        "outline": "#000000",
        "back": "#66000000",
        "outline_px": 5,
        "shadow_px": 3,
        "uppercase": True,
    },
    "highlight_karaoke": {
        "font_name": "Space Grotesk",
        "font_scale": 0.050,
        "bold": 1,
        "primary": "#FAF8F4",
        "secondary": "#2563EB",
        "outline": "#090D16",
        "back": "#B01D4ED8",
        "outline_px": 4,
        "shadow_px": 2,
        "uppercase": True,
    },
    "reels_box": {
        "font_name": "Inter",
        "font_scale": 0.044,
        "bold": 1,
        "primary": "#FFFFFF",
        "secondary": "#FACC15",
        "outline": "#111827",
        "back": "#CC111110",
        "border_style": 3,
        "outline_px": 10,
        "shadow_px": 0,
        "uppercase": False,
    },
    "kinetic_pop": {
        "font_name": "Syne",
        "font_scale": 0.052,
        "bold": 1,
        "primary": "#FFFFFF",
        "secondary": "#00C8E8",
        "outline": "#0B1220",
        "back": "#66000000",
        "outline_px": 5,
        "shadow_px": 3,
        "uppercase": True,
        "pop_anim": True,
    },
}


def escape_ffmpeg_filter_path(path: str) -> str:
    """Escape filesystem path safely for FFmpeg `ass=` / `subtitles=` filtergraph syntax."""
    norm = os.path.abspath(path).replace("\\", "/")
    return norm.replace(":", "\\:").replace("'", "\\'")


def _format_srt_ts(seconds: float) -> str:
    sec = max(0.0, float(seconds))
    total_ms = int(round(sec * 1000.0))
    ms = total_ms % 1000
    s = (total_ms // 1000) % 60
    m = (total_ms // 60000) % 60
    h = total_ms // 3600000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _format_ass_ts(seconds: float) -> str:
    sec = max(0.0, float(seconds))
    total_cs = int(round(sec * 100.0))
    cs = total_cs % 100
    s = (total_cs // 100) % 60
    m = (total_cs // 6000) % 60
    h = total_cs // 360000
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def _hex_to_ass_bgr(hex_str: str, default_rgb: str = "FFFFFF") -> str:
    """Convert `#RRGGBB` or `#AARRGGBB` into ASS `&HAABBGGRR`."""
    raw = (hex_str or "").strip().lstrip("#")
    if len(raw) == 8:
        aa, rr, gg, bb = raw[0:2], raw[2:4], raw[4:6], raw[6:8]
        return f"&H{aa.upper()}{bb.upper()}{gg.upper()}{rr.upper()}"
    if len(raw) == 6:
        rr, gg, bb = raw[0:2], raw[2:4], raw[4:6]
        return f"&H00{bb.upper()}{gg.upper()}{rr.upper()}"
    rr, gg, bb = default_rgb[0:2], default_rgb[2:4], default_rgb[4:6]
    return f"&H00{bb}{gg}{rr}"


def _sanitize_ass_text(text: str) -> str:
    return (
        (text or "")
        .replace("\\", " ")
        .replace("{", "(")
        .replace("}", ")")
        .replace("\r\n", "\\N")
        .replace("\n", "\\N")
        .strip()
    )


def _parse_srt_ts(ts_raw: str) -> float:
    cleaned = ts_raw.strip().replace(",", ".")
    parts = cleaned.split(":")
    if len(parts) != 3:
        return 0.0
    h, m, s = float(parts[0]), float(parts[1]), float(parts[2])
    return max(0.0, h * 3600.0 + m * 60.0 + s)


def parse_srt_to_segments(raw_srt: str) -> List[Dict[str, Any]]:
    """Parse UTF-8 SRT text blocks into structured `{start, end, text}` subtitle segments."""
    segments: List[Dict[str, Any]] = []
    if not raw_srt or not raw_srt.strip():
        return segments
    blocks = raw_srt.replace("\r\n", "\n").strip().split("\n\n")
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        ts_idx = next((i for i, ln in enumerate(lines) if "-->" in ln), -1)
        if ts_idx < 0:
            continue
        ts_parts = lines[ts_idx].split("-->")
        if len(ts_parts) != 2:
            continue
        start = _parse_srt_ts(ts_parts[0])
        end = max(start + 0.15, _parse_srt_ts(ts_parts[1]))
        text = " ".join(lines[ts_idx + 1 :]).strip()
        if text:
            segments.append({"start": round(start, 3), "end": round(end, 3), "text": text})
    return segments


def slice_segments_window(
    segments: List[Dict[str, Any]],
    clip_start_sec: float,
    clip_end_sec: float,
) -> List[Dict[str, Any]]:
    """Return subtitle segments overlapping `[clip_start_sec, clip_end_sec]` rebased to 0.0 clip time."""
    rebased: List[Dict[str, Any]] = []
    for seg in segments:
        s = float(seg.get("start", 0.0))
        e = float(seg.get("end", s + 0.5))
        if e <= clip_start_sec or s >= clip_end_sec:
            continue
        ns = max(0.0, s - clip_start_sec)
        ne = max(ns + 0.15, min(clip_end_sec, e) - clip_start_sec)
        item = {"start": round(ns, 3), "end": round(ne, 3), "text": seg.get("text", "")}
        words = seg.get("words")
        if isinstance(words, list) and words:
            rebased_words = []
            for w in words:
                ws = float(w.get("start", s))
                we = float(w.get("end", ws + 0.1))
                if we <= clip_start_sec or ws >= clip_end_sec:
                    continue
                rebased_words.append({
                    **w,
                    "start": round(max(0.0, ws - clip_start_sec), 3),
                    "end": round(max(0.05, min(clip_end_sec, we) - clip_start_sec), 3),
                })
            if rebased_words:
                item["words"] = rebased_words
        rebased.append(item)
    return rebased


def segments_to_srt(segments: List[Dict[str, Any]]) -> str:
    """Serialize timestamped transcript/caption segments into standard UTF-8 SRT."""
    lines: List[str] = []
    idx = 1
    for seg in segments:
        txt = str(seg.get("text") or "").strip()
        if not txt:
            continue
        start = float(seg.get("start", 0.0))
        end = max(start + 0.15, float(seg.get("end", start + 1.5)))
        lines.append(f"{idx}\n{_format_srt_ts(start)} --> {_format_srt_ts(end)}\n{txt}\n")
        idx += 1
    return "\n".join(lines)


def segments_to_ass(
    segments: List[Dict[str, Any]],
    width: int = 1080,
    height: int = 1920,
    preset: str = "viral_karaoke",
    brand_dna: Optional[Dict[str, Any]] = None,
) -> str:
    """
    Build a styled ASS (v4+) caption script adapted to frame aspect ratio,
    safe zones, BrandDNA fonts/palette, and optional word-level karaoke timing.
    """
    style_cfg = dict(CAPTION_PRESETS.get(preset, CAPTION_PRESETS["viral_karaoke"]))
    if isinstance(brand_dna, dict):
        typo = brand_dna.get("typography") or {}
        palette = brand_dna.get("palette") or {}
        if isinstance(typo, dict) and typo.get("headingFont"):
            style_cfg["font_name"] = str(typo["headingFont"])
        elif isinstance(typo, dict) and typo.get("bodyFont"):
            style_cfg["font_name"] = str(typo["bodyFont"])
        if isinstance(palette, dict) and palette.get("accent"):
            style_cfg["secondary"] = str(palette["accent"])
        elif isinstance(palette, dict) and palette.get("primary"):
            style_cfg["secondary"] = str(palette["primary"])

    short_edge = max(320, min(width, height))
    font_size = max(24, int(round(short_edge * float(style_cfg["font_scale"]))))
    # Portrait captions sit comfortably above social platform chrome (~15% bottom safe inset)
    margin_v = int(round(height * (0.15 if height > width else 0.09)))
    margin_lr = int(round(width * 0.08))

    primary_ass = _hex_to_ass_bgr(style_cfg["primary"], "FFFFFF")
    secondary_ass = _hex_to_ass_bgr(style_cfg["secondary"], "FFCC00")
    outline_ass = _hex_to_ass_bgr(style_cfg["outline"], "111111")
    back_ass = _hex_to_ass_bgr(style_cfg["back"], "000000")

    header = "\n".join([
        "[Script Info]",
        "ScriptType: v4.00+",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
        "",
        "[V4+ Styles]",
        (
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, "
            "BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, "
            "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding"
        ),
        (
            f"Style: Default,{style_cfg['font_name']},{font_size},{primary_ass},{secondary_ass},"
            f"{outline_ass},{back_ass},{style_cfg['bold']},0,0,0,100,100,0,0,{int(style_cfg.get('border_style', 1))},"
            f"{style_cfg['outline_px']},{style_cfg['shadow_px']},2,{margin_lr},{margin_lr},{margin_v},1"
        ),
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ])

    events: List[str] = []
    uppercase = bool(style_cfg.get("uppercase"))
    pop_anim = bool(style_cfg.get("pop_anim"))
    for seg in segments:
        start = float(seg.get("start", 0.0))
        end = max(start + 0.15, float(seg.get("end", start + 1.5)))
        words = seg.get("words")
        if isinstance(words, list) and words:
            parts: List[str] = []
            for w in words:
                wt = _sanitize_ass_text(str(w.get("word") or w.get("text") or ""))
                if not wt:
                    continue
                if uppercase:
                    wt = wt.upper()
                ws = float(w.get("start", start))
                we = max(ws + 0.05, float(w.get("end", ws + 0.2)))
                dur_cs = max(5, int(round((we - ws) * 100.0)))
                parts.append(f"{{\\kf{dur_cs}}}{wt}")
            line_text = " ".join(parts)
        else:
            line_text = _sanitize_ass_text(str(seg.get("text") or ""))
            if uppercase:
                line_text = line_text.upper()

        if not line_text:
            continue
        if pop_anim:
            line_text = r"{\t(0,110,\fscx112\fscy112)\t(110,240,\fscx100\fscy100)}" + line_text
        events.append(
            f"Dialogue: 0,{_format_ass_ts(start)},{_format_ass_ts(end)},Default,,0,0,0,,{line_text}"
        )

    return header + "\n" + "\n".join(events) + "\n"


def write_caption_files(
    segments: List[Dict[str, Any]],
    output_dir: str,
    stem: str,
    width: int = 1080,
    height: int = 1920,
    preset: str = "viral_karaoke",
    brand_dna: Optional[Dict[str, Any]] = None,
) -> Tuple[str, str]:
    """Write both `.srt` and `.ass` caption files into output_dir and return `(srt_path, ass_path)`."""
    os.makedirs(output_dir, exist_ok=True)
    safe_stem = "".join(c for c in stem if c.isalnum() or c in ("-", "_")) or "captions"
    srt_path = os.path.join(output_dir, f"{safe_stem}.srt")
    ass_path = os.path.join(output_dir, f"{safe_stem}.ass")

    with open(srt_path, "w", encoding="utf-8") as f_srt:
        f_srt.write(segments_to_srt(segments))
    with open(ass_path, "w", encoding="utf-8") as f_ass:
        f_ass.write(
            segments_to_ass(
                segments=segments,
                width=width,
                height=height,
                preset=preset,
                brand_dna=brand_dna,
            )
        )
    return srt_path, ass_path


async def burn_captions_video(
    input_video: str,
    subtitle_path: str,
    output_video: str,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
) -> str:
    """Burn ASS or SRT captions cleanly into input_video using an FFmpeg filter script."""
    if not os.path.isfile(input_video):
        raise FileNotFoundError(f"Video file not found: {input_video}")
    if not os.path.isfile(subtitle_path):
        raise FileNotFoundError(f"Subtitle file not found: {subtitle_path}")

    os.makedirs(os.path.dirname(os.path.abspath(output_video)), exist_ok=True)
    escaped = escape_ffmpeg_filter_path(subtitle_path)
    sub_ext = os.path.splitext(subtitle_path)[1].lower()
    filt_name = "ass" if sub_ext == ".ass" else "subtitles"

    profile = resolve_codec_profile(output_path=output_video, preset="fast", crf=21)
    args = [
        "-y",
        "-i", input_video,
        "-vf", f"{filt_name}=filename='{escaped}'",
        "-map", "0:v:0",
        "-map", "0:a?",
        *profile.output_args,
        output_video,
    ]
    res = await run_ffmpeg(args, timeout=300.0, progress_callback=progress_callback)
    if res.returncode != 0 or not os.path.isfile(output_video) or os.path.getsize(output_video) < 128:
        raise RuntimeError(f"Subtitle burn-in failed (rc={res.returncode}): {res.stderr[-500:]}")

    return output_video
