import raw from './timeline.json';
import type {Tone} from './theme';

// src/timeline.json is written by scripts/voice.py: the reel's script.json plus the frame of every spoken word.
export type Word = {w: string; f: number; t: number};
export type Beat = {
  id: string;
  from: number; // first frame of the beat (the cut)
  to: number; // first frame of the next beat
  label: string; // small caps line in the header
  say: string; // caption text, one token per spoken word
  words: Word[];
  hi?: Record<string, Tone>; // caption words that get a filled box
  tags?: Record<string, string>; // a tiny chip after a caption word
  exhibit: {type: string; [k: string]: unknown};
  wipe?: boolean; // the title-stack whip covers the cut into this beat
  flag?: boolean; // plants a flag on the axis
};
export type Timeline = {
  fps: number;
  frames: number;
  title: string;
  counter: string;
  theme: 'paper' | 'night';
  source?: string;
  stack?: string[];
  beats: Beat[];
};

export const timeline = raw as unknown as Timeline;

export const beatIndexAt = (frame: number) => {
  let i = 0;
  timeline.beats.forEach((b, k) => {
    if (frame >= b.from) i = k;
  });
  return i;
};

const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9₹%+−-]/g, '');

// Frame (relative to the beat's start) at which a caption word is spoken. "word#2" = its second occurrence.
// A number is a frame offset from the beat start. An unknown word falls back to `fallback` and is reported by voice.py.
export type Cue = (word: string | number | undefined, fallback?: number) => number;
export const cueFor = (beat: Beat): Cue => (word, fallback = 0) => {
  if (word === undefined) return fallback;
  if (typeof word === 'number') return word;
  const [w, n] = word.split('#');
  const hits = beat.words.filter((x) => norm(x.w) === norm(w));
  const hit = hits[n ? Number(n) - 1 : 0];
  return hit ? hit.f - beat.from : fallback;
};
