"""Build a silent animation timeline and SRT from the displayed captions."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"


def timestamp(seconds):
    minutes, ms = divmod(round(seconds * 1000), 60000)
    hours, minutes = divmod(minutes, 60)
    seconds, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def main():
    script = json.loads((ROOT / "script.json").read_text(encoding="utf-8"))
    scenes = []
    captions = []
    time = 0.0
    for index, scene in enumerate(script):
        start = time
        time += 1.0 if index else 2.2
        lines = []
        for line in scene["lines"]:
            zh = line["zh"].strip()
            en = line.get("en", "").strip()
            if not zh:
                raise ValueError(f"Missing caption in {scene['scene']}")
            duration = max(2.0, len(zh) / 5, len(en.split()) / 3)
            end = time + duration
            lines.append(dict(zh=zh, en=en, start=round(time, 3), end=round(end, 3)))
            captions.append(f"{len(captions)+1}\n{timestamp(time)} --> {timestamp(end)}\n{zh}\n{en}".strip())
            time = end + 0.45
        time += 0.45
        if index == len(script) - 1:
            time += 3.2
        scenes.append(dict(id=scene["scene"], start=round(start, 3), end=round(time, 3), lines=lines))
    timeline = json.dumps(dict(duration=round(time, 3), fps=30, scenes=scenes), ensure_ascii=False)
    BUILD.mkdir(exist_ok=True)
    (BUILD / "timeline.json").write_text(timeline, encoding="utf-8")
    (BUILD / "timeline.js").write_text("window.TIMELINE=" + timeline + ";", encoding="utf-8")
    (ROOT / "subtitles.srt").write_text("\n\n".join(captions) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
