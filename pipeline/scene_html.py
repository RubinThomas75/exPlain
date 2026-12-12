"""HTML shell around a scene builder's seek function.

Builders may also submit a full HTML document. The shell exists so a scene
cannot forget the timeline marker, the component marker, or window.__seek.
"""

from pipeline.errors import PipelineError

DOMAIN_MODULES = {
    "math": "shared math",
    "biology": "shared biology",
    "software": "shared software",
    "product": "shared software product",
}

_SHELL = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>exPlain scene</title>
<style>
  html, body { margin: 0; background: #000; color: #fff; }
  svg { display: block; width: 1280px; height: 720px; background: #000; shape-rendering: geometricPrecision; text-rendering: geometricPrecision; }
  .control { max-width: 1280px; display: grid; padding: 12px 28px 18px; grid-template-columns: auto 1fr auto; gap: 12px; align-items: center; }
  .control button { font: 600 14px "Latin Modern Roman", "Times New Roman", serif; background: #fff; color: #000; border: 0; border-radius: 4px; padding: 7px 12px; }
  .control input { width: 100%; }
  #transcript { margin: 0; grid-column: 1 / -1; font: 15px "Latin Modern Roman", "Times New Roman", serif; }
</style>
<!--EXPLAIN_COMPONENTS __MODULES__-->
<svg viewBox="0 0 1280 720" role="img" aria-label="Scene">
  <rect id="bg" width="1280" height="720" fill="#000000"></rect>
  <g id="world"></g>
  <g id="screen"></g>
</svg>
<section class="control" aria-label="Preview controls">
  <button id="play" type="button">Play</button>
  <input id="seek" type="range" min="0" value="0" step="0.01" aria-label="Seek">
  <output id="time"></output>
  <p id="transcript"></p>
</section>
<!--EXPLAIN_TIMELINE-->
<script>
const timeline = JSON.parse(document.getElementById("explain-timeline").textContent);
const world = document.getElementById("world");
const screen = document.getElementById("screen");
function assetURL(id, seconds) {
  const asset = (timeline.assets || []).find((item) => item.id === id);
  if (!asset) return "";
  if (asset.kind === "clip") {
    const index = Math.min(asset.count - 1, Math.max(0, Math.floor((seconds || 0) * (asset.fps || 30))));
    return asset.prefix + String(index + 1).padStart(6, "0") + ".png";
  }
  return asset.href || "";
}
window.__seek = function (seconds) {
  const clock = Explain.beatClock(timeline, seconds);
  const t = seconds;
  const index = clock.index;
  const beat = clock.beat;
  Explain.clear(world);
  Explain.clear(screen);
  const bg = (Explain.PALETTES[timeline.palette] || Explain.PALETTES.manim).bg;
  document.getElementById("bg").setAttribute("fill", bg);
  world.setAttribute("transform", Explain.cameraTransform(Explain.lockedCamera()));
__SEEK__
};
const preview = document.getElementById("seek");
const label = document.getElementById("time");
const transcript = document.getElementById("transcript");
function show(seconds) {
  window.__seek(seconds);
  const clock = Explain.beatClock(timeline, seconds);
  if (label) label.textContent = seconds.toFixed(2);
  if (transcript) transcript.textContent = clock.beat ? clock.beat.narration : "";
  if (preview && document.activeElement !== preview) preview.value = seconds;
}
document.getElementById("play").addEventListener("click", () => {
  const start = performance.now() - Number(preview.value) * 1000;
  const step = (now) => {
    const seconds = Math.min(timeline.duration, (now - start) / 1000);
    show(seconds);
    if (seconds < timeline.duration) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
});
preview.addEventListener("input", () => show(Number(preview.value)));
window.addEventListener("load", () => { preview.max = timeline.duration; show(0); });
</script>
</html>
"""


def modules_for(domain, requested=None):
    if requested:
        if isinstance(requested, str):
            return requested
        return " ".join(requested)
    if domain not in DOMAIN_MODULES:
        raise PipelineError(f"Unknown domain {domain}.")
    return DOMAIN_MODULES[domain]


def wrap_seek(seek_js, modules):
    if not isinstance(seek_js, str) or not seek_js.strip():
        raise PipelineError("seek_js is empty.")
    if "</script" in seek_js.lower():
        raise PipelineError("seek_js cannot close the script element.")
    indented = "\n".join(
        ("  " + line) if line.strip() else ""
        for line in seek_js.strip("\n").splitlines()
    )
    return _SHELL.replace("__MODULES__", modules).replace("__SEEK__", indented)


def validate_scene_html(html):
    if not isinstance(html, str) or "window.__seek" not in html:
        raise PipelineError("The scene HTML must define window.__seek.")
    if html.count("<!--EXPLAIN_TIMELINE-->") != 1:
        raise PipelineError("The scene must contain exactly one <!--EXPLAIN_TIMELINE--> marker.")
    if html.count("<!--EXPLAIN_COMPONENTS") != 1:
        raise PipelineError("The scene must contain exactly one <!--EXPLAIN_COMPONENTS ...--> marker.")
    return html
