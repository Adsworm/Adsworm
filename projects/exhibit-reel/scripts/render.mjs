// REEL=<slug> node scripts/render.mjs   voice.py (voice + word timings) → render → loudness master → out/<NAME>.mp4 + cover
//   --no-voice   keep the current public/voice.wav and src/timeline.json
//   FRAMES=0-240 render only that range · STILLS=30,95,210 write out/still-<frame>.png and stop (layout checks)
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import {execFileSync, spawnSync} from 'node:child_process';
import fs from 'node:fs';
import {browserExecutable, bundleProject, ID, licenseKey} from './_shared.mjs';

const NAME = process.env.REEL_NAME ?? `ADSWORM_${process.env.REEL ?? 'exhibit'}_9x16`;
const PY = process.env.VOICE_PYTHON ?? `${process.env.HOME}/.venvs/voice/bin/python`;
if (!process.argv.includes('--no-voice')) execFileSync(PY, ['scripts/voice.py'], {stdio: 'inherit'});
fs.mkdirSync('out', {recursive: true});
const serveUrl = await bundleProject();
const inputProps = {showSafeZones: process.env.SAFE === '1', withAudio: true};
const composition = await selectComposition({serveUrl, id: ID, inputProps, browserExecutable});
if (process.env.STILLS) {
  for (const f of process.env.STILLS.split(',').map(Number)) {
    await renderStill({serveUrl, composition, inputProps: {...inputProps, withAudio: false}, frame: Math.min(f, composition.durationInFrames - 1), output: `out/still-${String(f).padStart(4, '0')}.png`, browserExecutable});
  }
  console.log(`stills → out/still-*.png`);
  process.exit(0);
}
const frameRange = process.env.FRAMES ? process.env.FRAMES.split('-').map(Number) : null;
let last = -1;
const started = Date.now();
await renderMedia({
  serveUrl,
  composition,
  inputProps,
  codec: 'h264',
  crf: 18,
  pixelFormat: 'yuv420p',
  colorSpace: 'bt709',
  outputLocation: 'out/raw.mp4',
  frameRange,
  browserExecutable,
  licenseKey,
  onProgress: ({progress}) => {
    const pct = Math.floor(progress * 10) * 10;
    if (pct > last) console.log(`render ${(last = pct)}%`);
  },
});
console.log(`rendered in ${((Date.now() - started) / 1000).toFixed(1)}s`);
// Two-pass loudness to -14 LUFS, then a limiter so the true peak stays under -1.5 dBTP.
const target = 'I=-14:TP=-1.5:LRA=11';
const {stderr} = spawnSync('ffmpeg', ['-hide_banner', '-i', 'out/raw.mp4', '-af', `loudnorm=${target}:print_format=json`, '-f', 'null', '-'], {encoding: 'utf8'});
const m = JSON.parse(stderr.slice(stderr.lastIndexOf('{')));
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', 'out/raw.mp4', '-c:v', 'copy', '-af', `loudnorm=${target}:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true,alimiter=limit=0.78:level=false:attack=3:release=60`, '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', `out/${NAME}.mp4`]);
await renderStill({serveUrl, composition, inputProps: {...inputProps, withAudio: false}, frame: Number(process.env.COVER_FRAME ?? 60), output: `out/${NAME}_cover.png`, browserExecutable});
console.log(`→ out/${NAME}.mp4 · out/${NAME}_cover.png`);
