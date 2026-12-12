"""Score one explainer MP4 with the video judge prompt.

Optional. CI does not run it. With GEMINI_API_KEY or GOOGLE_API_KEY set, the
script sends the video to the Gemini generateContent API. Without a key, or
if that call fails, it writes a contact sheet and frames beside a filled
prompt so a vision model can score the stills.

    python3 evals/judge/run_judge.py out/dna.mp4 --question "What is DNA?" --domain biology --out evals/results/dna.md
"""

import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPT_PATH = Path(__file__).resolve().parent / "prompt.md"
MATH_NOTE = "Are equations transformed in place (term morphing) or swapped?"
PRODUCT_NOTE = (
    "This is a product-domain video: evaluate it against the light editorial product style "
    "(#f4f7fa neutral canvas, elevated white cards, clean sans-serif hierarchy, one product-blue accent, "
    "monospace pills for tool calls, persistent spatial anchors, and silent-first clarity of the user-facing flow) "
    "rather than black-background Computer Modern."
)


def load_prompt():
    text = PROMPT_PATH.read_text(encoding="utf-8")
    marker = "\n---\n"
    return text.split(marker, 1)[1].strip() if marker in text else text.strip()


def fill_prompt(question, domain):
    if domain == "math":
        note = MATH_NOTE
    elif domain == "product":
        note = PRODUCT_NOTE
    else:
        note = ""
    return load_prompt().replace("{QUESTION}", question).replace("{DOMAIN_NOTE}", note)


def api_key():
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""


def write_frames(video, folder):
    """Contact sheet plus one still every two seconds. Returns the sheet path."""
    folder.mkdir(parents=True, exist_ok=True)
    sheet = folder / "contact.jpg"
    frames = folder / "frames"
    frames.mkdir(exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(video),
         "-vf", "fps=1/2,scale=320:-1,tile=6x4", "-update", "1", str(sheet)],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(video),
         "-vf", "fps=1/2,scale=640:-1", str(frames / "frame-%03d.jpg")],
        check=True,
    )
    return sheet


def _post_json(url, payload, key):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        return json.loads(response.read().decode("utf-8"))


def _response_text(payload):
    chunks = []
    for candidate in payload.get("candidates") or []:
        content = candidate.get("content") or {}
        for part in content.get("parts") or []:
            if part.get("text"):
                chunks.append(part["text"])
    if chunks:
        return "\n".join(chunks).strip()
    raise RuntimeError(f"Gemini returned no text: {json.dumps(payload)[:500]}")


def judge_with_gemini(video, prompt, model):
    """Send an MP4 inline when it is small enough for the generateContent body."""
    key = api_key()
    raw = Path(video).read_bytes()
    if len(raw) > 18 * 1024 * 1024:
        raise RuntimeError("Video is over 18MB. Extract frames, or upload it with the Files API by hand.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{
            "role": "user",
            "parts": [
                {"inlineData": {"mimeType": "video/mp4", "data": base64.b64encode(raw).decode("ascii")}},
                {"text": prompt},
            ],
        }]
    }
    return _response_text(_post_json(url, payload, key))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--question", required=True)
    parser.add_argument("--domain", default="", choices=["", "biology", "math", "product", "software"])
    parser.add_argument("--out", type=Path, help="Where to write the judge markdown")
    parser.add_argument("--model", default=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"))
    parser.add_argument("--frames-dir", type=Path, help="Fallback stills directory")
    args = parser.parse_args(argv)
    if not args.video.is_file():
        raise SystemExit(f"No video at {args.video}")
    prompt = fill_prompt(args.question, args.domain)
    frames_dir = args.frames_dir or (args.out.parent / f"{args.video.stem}-frames" if args.out else args.video.with_suffix(""))
    text = None
    note = ""
    if api_key():
        try:
            text = judge_with_gemini(args.video, prompt, args.model)
            note = f"Judged with {args.model}."
        except (OSError, urllib.error.URLError, RuntimeError, json.JSONDecodeError) as error:
            note = f"Gemini call failed ({error}). Frames were written instead."
    else:
        note = "No GEMINI_API_KEY or GOOGLE_API_KEY. Frames were written for a vision model."
    sheet = write_frames(args.video, frames_dir)
    body = text if text else f"{note}\n\n{prompt}\n\nContact sheet: {sheet}\nFrames: {frames_dir / 'frames'}\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(body if text else f"# Judge not run\n\n{body}", encoding="utf-8")
        print(args.out)
    else:
        print(body)
    if text:
        print(note, file=sys.stderr)
    else:
        print(note, file=sys.stderr)
        return 0
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"ffmpeg failed: {error}") from error
