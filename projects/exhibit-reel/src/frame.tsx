import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile} from 'remotion';
import {ease, Flag, Kicker} from './kit';
import {Sfx} from './Sfx';
import {AXIS_Y, body, CAPTION_Y, H, MARGIN, type Theme, type Tone, W} from './theme';
import {type Beat, timeline, type Word} from './time';

// The furniture that never leaves the frame: paper ground, header line, ghost number, caption line, axis.
const CLAMP = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const two = (n: number) => String(n).padStart(2, '0');
const bare = (w: string) => w.replace(/[.,:;?!]+$/, '');
const key = (w: string) => bare(w).toLowerCase();

export const Paper: React.FC<{th: Theme}> = ({th}) => (
  <AbsoluteFill style={{background: `linear-gradient(180deg, ${th.bg} 0%, ${th.bg} 55%, ${th.bg2} 100%)`}}>
    <Img src={staticFile('paper.png')} style={{width: W, height: H, mixBlendMode: th.name === 'paper' ? 'multiply' : 'soft-light', opacity: th.name === 'paper' ? 0.6 : 0.25}} />
  </AbsoluteFill>
);

export const Header: React.FC<{th: Theme; label: string; n: number; f: number}> = ({th, label, n, f}) => (
  <div style={{position: 'absolute', left: MARGIN, top: 246, width: W - 2 * MARGIN}}>
    <div style={{height: 3, background: th.ink}} />
    <div style={{display: 'flex', justifyContent: 'space-between', marginTop: 16, opacity: ease(f, 0, 5), transform: `translateY(${(1 - ease(f, 0, 6)) * 8}px)`}}>
      <Kicker color={th.ink} size={21}>{label}</Kicker>
      <Kicker color={th.ink} size={21}>{`${timeline.counter} ${two(n)}`}</Kicker>
    </div>
  </div>
);

// The beat number, enormous and barely there, behind the axis.
export const Ghost: React.FC<{th: Theme; n: number; f: number}> = ({th, n, f}) => (
  <div style={{position: 'absolute', left: 40, top: 1210, fontFamily: body, fontWeight: 900, fontSize: 640, lineHeight: 1, letterSpacing: -34, color: th.ghost, transform: `translateY(${(1 - ease(f, 0, 8)) * 36}px)`}}>{two(n)}</div>
);

// Progress along the beats: a dot that travels, a line that fills, flags on the beats that matter.
export const Axis: React.FC<{th: Theme; i: number; frame: number}> = ({th, i, frame}) => {
  const beats = timeline.beats;
  const n = beats.length;
  const span = W - 2 * MARGIN;
  const xOf = (k: number) => (n > 1 ? (k / (n - 1)) * span : 0);
  const prev = xOf(Math.max(0, i - 1));
  const x = prev + (xOf(i) - prev) * ease(frame, beats[i].from, 9);
  const acc = th.tone.accent.fill;
  return (
    <div style={{position: 'absolute', left: MARGIN, top: AXIS_Y, width: span, height: 90}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: span, height: 3, background: th.ink, opacity: 0.22}} />
      <div style={{position: 'absolute', left: 0, top: -1, width: x, height: 5, background: th.ink}} />
      {beats.map((b, k) => (
        <React.Fragment key={b.id}>
          <div style={{position: 'absolute', left: xOf(k) - 1, top: 4, width: 2, height: k % 2 ? 6 : 11, background: th.ink, opacity: 0.55}} />
          {k % 2 === 0 ? <div style={{position: 'absolute', left: xOf(k) - 30, top: 22, width: 60, textAlign: 'center', fontFamily: body, fontWeight: 800, fontSize: 16, color: th.ink}}>{two(k + 1)}</div> : null}
          {b.flag && k <= i ? <Flag f={frame} at={b.from + 5} x={xOf(k) - 3} y={0} color={acc} pole={th.ink} /> : null}
        </React.Fragment>
      ))}
      <div style={{position: 'absolute', left: x - 12, top: -11, width: 24, height: 24, borderRadius: 24, boxSizing: 'border-box', background: th.bg, border: `5px solid ${th.ink}`}} />
      <div style={{position: 'absolute', left: 0, top: 52, width: span - 150, fontFamily: body, fontWeight: 600, fontSize: 17, lineHeight: 1.3, color: th.sub}}>{timeline.source ?? ''}</div>
      <div style={{position: 'absolute', right: 0, top: 52, fontFamily: body, fontWeight: 600, fontSize: 17, color: th.sub}}>{`${timeline.counter[0]}${timeline.counter.slice(1).toLowerCase()} ${i + 1} of ${n}`}</div>
    </div>
  );
};

// Captions: two to four words at a time, each arriving on the voice. A new phrase replaces the last one; the next
// word waits in grey. Words listed in `hi` get a filled box, words in `tags` a tiny chip after them.
export const phrases = (words: Word[], hi: Record<string, Tone> = {}) => {
  const out: Word[][] = [];
  let cur: Word[] = [];
  for (const w of words) {
    const len = cur.reduce((s, x) => s + bare(x.w).length + 1, 0);
    const stop = cur.length > 0 && /[.,:;?!]$/.test(cur[cur.length - 1].w);
    if (cur.length && (stop || cur.length >= 4 || len + bare(w.w).length > 17 || (hi[key(w.w)] && cur.length >= 2))) {
      out.push(cur);
      cur = [];
    }
    cur.push(w);
  }
  if (cur.length) out.push(cur);
  // no orphans: a last word on its own joins the phrase before it, unless that phrase ended a sentence
  for (let i = out.length - 1; i > 0; i--) {
    const prev = out[i - 1];
    const chars = [...prev, ...out[i]].reduce((s, x) => s + bare(x.w).length + 1, 0);
    if (out[i].length === 1 && !/[.?!:]$/.test(prev[prev.length - 1].w) && chars <= 25) out.splice(i - 1, 2, [...prev, ...out[i]]);
  }
  return out;
};

export const Caption: React.FC<{th: Theme; beat: Beat; frame: number}> = ({th, beat, frame}) => {
  const hi = Object.fromEntries(Object.entries(beat.hi ?? {}).map(([k, v]) => [k.toLowerCase(), v]));
  const tags = Object.fromEntries(Object.entries(beat.tags ?? {}).map(([k, v]) => [k.toLowerCase(), v]));
  const groups = phrases(beat.words, hi);
  let g = groups[0];
  for (const x of groups) if (frame >= x[0].f - 2) g = x;
  if (!g || frame < g[0].f - 4) return null;
  const nextIdx = g.findIndex((w) => frame < w.f - 1);
  return (
    <div style={{position: 'absolute', left: MARGIN, top: CAPTION_Y, width: W - 2 * MARGIN, display: 'flex', flexWrap: 'wrap', alignItems: 'center', columnGap: 18, rowGap: 6, fontFamily: body, fontWeight: 800, fontSize: 76, letterSpacing: -2.8, lineHeight: 1.14, color: th.ink}}>
      {g.map((w, k) => {
        const u = interpolate(frame, [w.f - 2, w.f + 2], [0, 1], CLAMP);
        const waiting = k === nextIdx && u === 0;
        if (u === 0 && !waiting) return null;
        const tone = hi[key(w.w)];
        const tag = tags[key(w.w)];
        const c = tone ? th.tone[tone] : null;
        return (
          <span key={`${w.f}-${k}`} style={{display: 'inline-flex', alignItems: 'center', gap: 10, opacity: waiting ? 0.2 : 0.25 + 0.75 * u, transform: `translateY(${(1 - u) * (waiting ? 0 : 10)}px)`}}>
            <span style={c && !waiting ? {background: c.fill, color: c.on, padding: '0 16px 4px', borderRadius: 12, clipPath: `inset(0 ${(1 - u) * 100}% 0 0 round 12px)`} : undefined}>{bare(w.w)}</span>
            {tag && !waiting ? <span style={{fontSize: 20, letterSpacing: 0.6, fontWeight: 800, border: `2.5px solid ${th.ink}`, borderRadius: 7, padding: '3px 7px', lineHeight: 1, opacity: u}}>{tag}</span> : null}
          </span>
        );
      })}
    </div>
  );
};

// The title-stack whip: a slanted pile of slabs crosses the frame and hides the cut into the next chapter.
export const WIPE_BEFORE = 8;
export const WIPE_AFTER = 8;
const WIPE_TONES: Tone[] = ['ink', 'accent', 'gold', 'bright', 'ink', 'steel', 'accent', 'gold', 'ink', 'bright', 'accent', 'steel', 'gold'];
export const Wipe: React.FC<{th: Theme; frame: number}> = ({th, frame}) => {
  const b = timeline.beats.find((x, k) => k > 0 && x.wipe && frame >= x.from - WIPE_BEFORE && frame < x.from + WIPE_AFTER);
  if (!b) return null;
  const t = frame - (b.from - WIPE_BEFORE);
  const u = t / (WIPE_BEFORE + WIPE_AFTER);
  const y = interpolate(u, [0, 1], [2250, -3050]); // at the cut (u = 0.5) the pile covers the whole frame
  const titles = timeline.stack?.length ? timeline.stack : [timeline.title];
  const speed = Math.sin(Math.PI * u);
  return (
    <AbsoluteFill style={{zIndex: 60}}>
      <Sfx name="whoosh" t={t} />
      <div style={{position: 'absolute', left: -260, top: 0, width: 1700, transform: `translateY(${y}px) rotate(-8deg)`, filter: `blur(${1.5 + 3.5 * speed}px)`}}>
        {WIPE_TONES.map((tone, k) => {
          const c = th.tone[tone];
          return (
            <div key={k} style={{height: 196, marginBottom: 22, marginLeft: (k % 3) * 46, borderRadius: 18, background: c.fill, boxShadow: `0 18px 0 ${c.deep}, 0 40px 46px ${th.shadow}`, display: 'flex', alignItems: 'center', gap: 34, paddingLeft: 300, color: c.on, fontFamily: body, fontWeight: 800, fontSize: 86, letterSpacing: -3, whiteSpace: 'nowrap'}}>
              <span style={{width: 62, height: 62, borderRadius: 16, background: c.on, display: 'inline-flex', alignItems: 'center', justifyContent: 'center'}}>
                <span style={{width: 26, height: 26, borderRadius: 26, background: c.fill}} />
              </span>
              {titles[k % titles.length]}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// What Instagram covers on a Reel (top bar, caption and buttons). Shown with showSafeZones for layout checks only.
export const SafeZones: React.FC = () => (
  <AbsoluteFill style={{zIndex: 90, pointerEvents: 'none'}}>
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: 220, background: 'rgba(255,0,80,.14)'}} />
    <div style={{position: 'absolute', left: 0, top: H - 380, width: W, height: 380, background: 'rgba(255,0,80,.14)'}} />
    <div style={{position: 'absolute', left: W - 140, top: 960, width: 140, height: 580, background: 'rgba(255,0,80,.14)'}} />
  </AbsoluteFill>
);
