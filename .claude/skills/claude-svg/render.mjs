// Render a claude-svg file to MP4: seek the SMIL clock frame by frame in headless
// Chromium, pipe PNGs to ffmpeg, and mux the audio decoded from the same SVG.
// Usage: node render.mjs episode.svg out.mp4 [fps=24]
import { spawn, spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";
import { chromium } from "playwright-core";

const [svgArg, outArg, fpsArg = "24"] = process.argv.slice(2);
if (!svgArg || !outArg) {
  console.error("usage: node render.mjs in.svg out.mp4 [fps]");
  process.exit(1);
}
const svgPath = resolve(svgArg), out = resolve(outArg), fps = Number(fpsArg);
const svg = readFileSync(svgPath, "utf8");
const [, w, h] = svg.match(/viewBox="0 0 (\d+) (\d+)"/).map(Number);
const head = svg.match(/<audio\s[^>]*>/)[0];
const attr = (k) => Number(head.match(new RegExp(` ${k}="([^"]*)"`))[1]);
const total = attr("samples") / attr("rate");

function fallbackChromium() {
  const cache = join(homedir(), "Library/Caches/ms-playwright");
  const dirs = existsSync(cache) ? readdirSync(cache).filter((d) => d.startsWith("chromium_headless_shell-")).sort() : [];
  for (const d of dirs.reverse()) {
    const p = join(cache, d, "chrome-headless-shell-mac-arm64", "chrome-headless-shell");
    if (existsSync(p)) return p;
  }
  return undefined;
}

let browser;
try {
  browser = await chromium.launch();
} catch {
  browser = await chromium.launch({ executablePath: fallbackChromium() });
}
const page = await browser.newPage({ viewport: { width: w, height: h } });
await page.goto("file://" + svgPath);
await page.evaluate(() => { document.getElementById("play-overlay").style.display = "none"; });

const raw = out.replace(/\.mp4$/, ".audio.f32");
const here = new URL(".", import.meta.url).pathname;
const dec = spawnSync("node", [join(here, "tools/decode.js"), svgPath, raw], { stdio: "inherit" });
if (dec.status !== 0) throw new Error("audio decode failed");

const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-i", "-",
  "-f", "f32le", "-ar", String(attr("rate")), "-ac", "1", "-i", raw, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
  "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });

const frames = Math.ceil(total * fps);
for (let i = 0; i < frames; i++) {
  await page.evaluate((t) => { for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; } }, i / fps);
  const png = await page.screenshot({ type: "png" });
  if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once("drain", r));
  if (i % (fps * 10) === 0) process.stdout.write(`frame ${i}/${frames}\n`);
}
ff.stdin.end();
await new Promise((r) => ff.on("close", r));
await browser.close();
process.stdout.write(`wrote ${out} (${total.toFixed(1)}s)\n`);
