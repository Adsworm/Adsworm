import React from 'react';
import {Easing, interpolate, random, spring} from 'remotion';
import {Sfx, type SfxName} from './Sfx';
import {body, type Theme, type Tone} from './theme';

// The tactile parts every exhibit is built from. All of them take `f`, the frame counted from the beat's start,
// and `at`, the frame they appear on. A part that appears plays its own sound.
const CLAMP = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const ease = (f: number, at: number, dur = 10) => interpolate(f, [at, at + dur], [0, 1], {...CLAMP, easing: Easing.out(Easing.cubic)});
export const inOut = (f: number, at: number, dur = 12) => interpolate(f, [at, at + dur], [0, 1], {...CLAMP, easing: Easing.inOut(Easing.cubic)});

// Pop: quick scale-up with a small settle, never a bounce.
export const pop = (f: number, at: number) => {
  const t = f - at;
  if (t < 0) return {opacity: 0, scale: 0.86};
  const s = spring({frame: t, fps: 30, config: {damping: 15, stiffness: 240, mass: 0.6}});
  return {opacity: Math.min(1, t / 2), scale: 0.86 + 0.14 * s};
};

export const Pop: React.FC<{f: number; at: number; x: number; y: number; rot?: number; sound?: SfxName | null; z?: number; children: React.ReactNode}> = ({f, at, x, y, rot = 0, sound = 'pop', z, children}) => {
  const p = pop(f, at);
  if (p.opacity <= 0) return null;
  return (
    <div style={{position: 'absolute', left: x, top: y, opacity: p.opacity, transform: `translateY(${(1 - p.scale) * 90}px) scale(${p.scale}) rotate(${rot}deg)`, transformOrigin: '50% 60%', zIndex: z}}>
      {sound ? <Sfx name={sound} t={f - at} /> : null}
      {children}
    </div>
  );
};

export const Card: React.FC<{th: Theme; w: number; h?: number; pad?: number; line?: string; radius?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({th, w, h, pad = 28, line, radius = 22, style, children}) => (
  <div
    style={{
      width: w,
      height: h,
      padding: pad,
      boxSizing: 'border-box',
      background: th.card,
      color: th.cardInk,
      borderRadius: radius,
      border: `${line ? 4 : 1.5}px solid ${line ?? th.hair}`,
      boxShadow: `0 3px 0 ${th.hair}, 0 26px 44px ${th.shadow}`,
      fontFamily: body,
      ...style,
    }}
  >
    {children}
  </div>
);

// A thick slab: flat face, a darker lip underneath, a soft shadow. The reference's bars, buttons and banners.
export const Slab: React.FC<{th: Theme; tone: Tone; w: number; h: number; depth?: number; radius?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({th, tone, w, h, depth = 14, radius = 14, style, children}) => {
  const c = th.tone[tone];
  return (
    <div
      style={{
        width: w,
        height: h,
        boxSizing: 'border-box',
        background: `linear-gradient(180deg, ${c.fill} 0%, ${c.fill} 70%, ${c.deep} 160%)`,
        color: c.on,
        borderRadius: radius,
        boxShadow: `0 ${depth}px 0 ${c.deep}, 0 ${depth + 18}px 30px ${th.shadow}`,
        fontFamily: body,
        fontWeight: 800,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

export const Chip: React.FC<{th: Theme; tone?: Tone | 'line'; size?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({th, tone = 'ink', size = 24, children, style}) => {
  const c = tone === 'line' ? null : th.tone[tone];
  return (
    <span
      style={{
        display: 'inline-block',
        padding: `${size * 0.3}px ${size * 0.6}px`,
        borderRadius: size * 0.42,
        background: c ? c.fill : th.card,
        color: c ? c.on : th.cardInk,
        border: c ? 'none' : `2.5px solid ${th.cardInk}`,
        fontFamily: body,
        fontWeight: 800,
        fontSize: size,
        lineHeight: 1,
        letterSpacing: -0.4,
        whiteSpace: 'nowrap',
        boxShadow: `0 8px 16px ${th.shadow}`,
        ...style,
      }}
    >
      {children}
    </span>
  );
};

// Small caps label: the header line and every kicker inside a card.
export const Kicker: React.FC<{color: string; size?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({color, size = 20, children, style}) => (
  <div style={{fontFamily: body, fontWeight: 800, fontSize: size, letterSpacing: size * 0.14, textTransform: 'uppercase', color, lineHeight: 1.1, ...style}}>{children}</div>
);

// Rubber stamp: slams down from large, with a thump.
export const Stamp: React.FC<{th: Theme; f: number; at: number; x: number; y: number; text: string; tone?: Tone; rot?: number; size?: number}> = ({th, f, at, x, y, text, tone = 'accent', rot = -6, size = 44}) => {
  const t = f - at;
  if (t < 0) return null;
  const s = interpolate(t, [0, 5], [1.9, 1], {...CLAMP, easing: Easing.out(Easing.cubic)});
  const c = th.tone[tone].fill;
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `rotate(${rot}deg) scale(${s})`, opacity: Math.min(1, t / 2), zIndex: 30}}>
      <Sfx name="thump" t={t} volume={0.34} />
      <div style={{border: `5px solid ${c}`, color: c, background: th.card, borderRadius: 12, padding: `${size * 0.22}px ${size * 0.5}px`, fontFamily: body, fontWeight: 900, fontSize: size, letterSpacing: size * 0.06, textTransform: 'uppercase', whiteSpace: 'nowrap', lineHeight: 1}}>{text}</div>
    </div>
  );
};

// A number that rolls to its value; the digits blur while they move.
export const Roll: React.FC<{f: number; at: number; to: number; from?: number; dur?: number; prefix?: string; suffix?: string; decimals?: number; style?: React.CSSProperties; sound?: boolean}> = ({f, at, to, from = 0, dur = 16, prefix = '', suffix = '', decimals = 0, style, sound = true}) => {
  const u = ease(f, at, dur);
  const v = from + (to - from) * u;
  const moving = u > 0 && u < 1;
  const txt = Math.abs(v).toLocaleString('en-IN', {minimumFractionDigits: decimals, maximumFractionDigits: decimals});
  const sign = prefix || (v < 0 ? '−' : '');
  return (
    <span style={{fontVariantNumeric: 'tabular-nums', ...style}}>
      {sound ? <Sfx name="tick" t={f - at} /> : null}
      {sign}
      <span style={{filter: moving ? `blur(${2.2 * (1 - u)}px)` : undefined}}>{txt}</span>
      {suffix}
    </span>
  );
};

// Text typed letter by letter with a caret.
export const Typed: React.FC<{f: number; at: number; text: string; cps?: number; caret?: string}> = ({f, at, text, cps = 26, caret = '#1B5EF7'}) => {
  const t = f - at;
  if (t < 0) return null;
  const n = Math.min(text.length, Math.floor((t / 30) * cps) + 1);
  const done = n >= text.length;
  return (
    <span>
      {text.slice(0, n)}
      {!done || Math.floor(t / 8) % 2 === 0 ? <span style={{display: 'inline-block', width: 3, height: '0.95em', background: caret, marginLeft: 3, verticalAlign: '-0.12em', opacity: done ? 0.6 : 1}} /> : null}
    </span>
  );
};

// Mouse pointer that travels between points and clicks. pts: [{x, y, f}] in stage pixels; clicks: frames.
export const Cursor: React.FC<{f: number; pts: {x: number; y: number; f: number}[]; clicks?: number[]}> = ({f, pts, clicks = []}) => {
  if (f < pts[0].f - 4) return null;
  let x = pts[0].x;
  let y = pts[0].y;
  for (let i = 1; i < pts.length; i++) {
    const u = inOut(f, pts[i - 1].f, Math.max(1, pts[i].f - pts[i - 1].f));
    if (f >= pts[i - 1].f) {
      x = pts[i - 1].x + (pts[i].x - pts[i - 1].x) * u;
      y = pts[i - 1].y + (pts[i].y - pts[i - 1].y) * u;
    }
  }
  const click = clicks.find((c) => f >= c && f < c + 12);
  const press = click !== undefined ? interpolate(f - click, [0, 3, 8], [1, 0.82, 1], CLAMP) : 1;
  return (
    <div style={{position: 'absolute', left: x, top: y, zIndex: 40, opacity: Math.min(1, (f - pts[0].f + 4) / 4)}}>
      {click !== undefined ? (
        <>
          <Sfx name="tick" t={f - click} volume={0.3} rate={0.8} />
          <div style={{position: 'absolute', left: -30, top: -30, width: 60, height: 60, borderRadius: 60, border: '4px solid #1B5EF7', opacity: 1 - (f - click) / 12, transform: `scale(${0.4 + (f - click) / 9})`}} />
        </>
      ) : null}
      <svg width="46" height="54" viewBox="0 0 23 27" style={{transform: `scale(${press})`, transformOrigin: '0 0', filter: 'drop-shadow(0 4px 5px rgba(0,0,0,.35))'}}>
        <path d="M2 2 L2 21 L7.2 16.4 L10.6 24.6 L14 23.2 L10.6 15.2 L17.4 15.2 Z" fill="#FFFFFF" stroke="#080C14" strokeWidth="1.8" strokeLinejoin="round" />
      </svg>
    </div>
  );
};

export const Flag: React.FC<{f: number; at: number; x: number; y: number; color: string; pole?: string; size?: number}> = ({f, at, x, y, color, pole = '#080C14', size = 1}) => {
  const p = pop(f, at);
  if (p.opacity <= 0) return null;
  return (
    <svg width={34 * size} height={44 * size} viewBox="0 0 34 44" style={{position: 'absolute', left: x, top: y - 44 * size, opacity: p.opacity, transform: `scale(${p.scale})`, transformOrigin: '10% 100%', overflow: 'visible'}}>
      <rect x="2" y="2" width="3.5" height="42" rx="1.5" fill={pole} />
      <path d="M5.5 4 L30 8.5 L24 14 L30 20 L5.5 22 Z" fill={color} />
    </svg>
  );
};

// A burst of small dots: the punctuation of the style. Deterministic by seed.
export const Confetti: React.FC<{f: number; at: number; x: number; y: number; colors: string[]; n?: number; seed?: string; spread?: number}> = ({f, at, x, y, colors, n = 14, seed = 'c', spread = 1}) => {
  const t = f - at;
  if (t < 0 || t > 26) return null;
  return (
    <>
      {Array.from({length: n}, (_, i) => {
        const a = random(`${seed}a${i}`) * Math.PI * 2;
        const v = (7 + random(`${seed}v${i}`) * 13) * spread;
        const r = 3 + random(`${seed}r${i}`) * 6;
        const px = x + Math.cos(a) * v * t * 0.9;
        const py = y + Math.sin(a) * v * t * 0.9 + 0.55 * t * t;
        return <div key={i} style={{position: 'absolute', left: px, top: py, width: r * 2, height: r * (i % 3 ? 2 : 1), borderRadius: i % 3 ? r : 2, background: colors[i % colors.length], opacity: interpolate(t, [0, 14, 26], [1, 1, 0], CLAMP), transform: `rotate(${a * 57 + t * 9}deg)`, zIndex: 35}} />;
      })}
    </>
  );
};

// A hand-drawn loop around something (the "this one" mark).
export const Loop: React.FC<{f: number; at: number; x: number; y: number; w: number; h: number; color: string; stroke?: number}> = ({f, at, x, y, w, h, color, stroke = 7}) => {
  const u = ease(f, at, 12);
  if (u <= 0) return null;
  const len = Math.PI * (w + h) * 0.62;
  return (
    <svg width={w + 40} height={h + 40} viewBox={`-20 -20 ${w + 40} ${h + 40}`} style={{position: 'absolute', left: x - 20, top: y - 20, zIndex: 25, overflow: 'visible'}}>
      <Sfx name="swish" t={f - at} />
      <ellipse cx={w / 2} cy={h / 2} rx={w / 2} ry={h / 2} fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeDasharray={len * 1.06} strokeDashoffset={len * 1.06 * (1 - u)} transform={`rotate(-4 ${w / 2} ${h / 2})`} />
    </svg>
  );
};
