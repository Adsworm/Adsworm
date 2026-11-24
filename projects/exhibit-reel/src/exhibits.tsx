import React from 'react';
import {Card, Chip, Confetti, Cursor, ease, inOut, Kicker, Loop, Pop, pop, Roll, Slab, Stamp, Typed} from './kit';
import {Sfx} from './Sfx';
import {body, display, MARGIN, SERIES, STAGE, type Theme, type Tone} from './theme';
import type {Beat, Cue} from './time';

// One exhibit per beat. Each is a small scene on the 900 x 760 stage, driven only by its props in script.json
// and by the words of its beat: `at("word")` is the frame that word is spoken, counted from the beat's start.
/* eslint-disable @typescript-eslint/no-explicit-any */
export type X = {f: number; at: Cue; th: Theme; p: Record<string, any>; beat: Beat};
const dots = (th: Theme) => [th.ink, th.tone.accent.fill, th.tone.gold.fill];
const mono = '"DM Mono", ui-monospace, Menlo, monospace';

// bars: slabs that grow from the left edge, a number rolling at the end of each.
// rows: [{label, value, tone?, at?, shrinkTo?, shrinkAt?}] · prefix · suffix · max · values: false hides numbers
const Bars: React.FC<X> = ({f, at, th, p}) => {
  const rows = p.rows as any[];
  const max = p.max ?? Math.max(...rows.map((r) => r.value));
  const gap = Math.min(250, 750 / rows.length);
  const slabH = Math.min(132, gap * 0.54);
  const reach = p.values === false ? 480 : 460;
  return (
    <>
      {rows.map((r, i) => {
        const a = at(r.at, 4 + i * 7);
        const g = ease(f, a, 14);
        if (g <= 0) return null;
        const full = 130 + (r.value / max) * reach;
        const sh = r.shrinkTo == null ? 0 : inOut(f, at(r.shrinkAt, a + 22), 14);
        const w = full * g * (1 - sh * (1 - (r.shrinkTo ?? 1)));
        const tone: Tone = r.tone ?? SERIES[i % SERIES.length];
        return (
          <div key={i} style={{position: 'absolute', left: -MARGIN, top: 14 + i * gap, height: slabH}}>
            <Sfx name="swish" t={f - a} />
            {sh > 0 ? <div style={{position: 'absolute', left: 0, top: 0, width: MARGIN + full, height: slabH, boxSizing: 'border-box', borderRadius: '0 14px 14px 0', border: `4px dashed ${th.tone[tone].fill}`, opacity: 0.55}} /> : null}
            <Slab th={th} tone={tone} w={MARGIN + w} h={slabH} style={{borderRadius: '0 14px 14px 0'}} />
            <div style={{position: 'absolute', left: MARGIN + w + 26, top: -6, whiteSpace: 'nowrap', fontFamily: body, color: th.ink, opacity: ease(f, a + 3, 6)}}>
              {p.values === false ? null : (
                <div style={{fontWeight: 800, fontSize: 92, letterSpacing: -4.5, lineHeight: 1}}>
                  <Roll f={f} at={a} to={r.value} from={r.from ?? 0} prefix={p.prefix} suffix={p.suffix} dur={16} />
                </div>
              )}
              <div style={{fontWeight: 700, fontSize: p.values === false ? 46 : 30, marginTop: p.values === false ? slabH * 0.24 : 6, color: p.values === false ? th.ink : th.tone.accent.fill, letterSpacing: -0.4}}>{r.label}</div>
            </div>
          </div>
        );
      })}
      {p.note ? (
        <Pop f={f} at={at(p.noteAt, 30)} x={0} y={rows.length * gap}>
          <Chip th={th} tone="accent" size={26}>{p.note}</Chip>
        </Pop>
      ) : null}
    </>
  );
};

// tiles: "this many of them". A counter and a grid of small cards, then chips that split the total.
// count · label · groups: [{n, label, tone?}] · at · cols
const Tiles: React.FC<X> = ({f, at, th, p}) => {
  const count = p.count as number;
  const cols = p.cols ?? 6;
  const a = at(p.at, 6);
  const w = (STAGE.w - (cols - 1) * 18) / cols;
  const groups = (p.groups ?? []) as {n: number; label: string; tone?: Tone}[];
  const toneOf = (i: number) => {
    let s = 0;
    for (const g of groups) {
      s += g.n;
      if (i < s) return g.tone ?? 'ink';
    }
    return 'ink' as Tone;
  };
  const rows = Math.ceil(count / cols);
  const shown = Math.max(0, Math.min(count, Math.floor((f - a) / 1.3) + 1));
  return (
    <>
      <div style={{position: 'absolute', left: 0, top: -18, display: 'flex', alignItems: 'center', gap: 26, fontFamily: body, color: th.ink}}>
        <span style={{fontWeight: 900, fontSize: 190, letterSpacing: -9, lineHeight: 1}}>{f < a ? 0 : shown}</span>
        <span style={{opacity: pop(f, a + 2).opacity, transform: `scale(${pop(f, a + 2).scale})`}}>
          <Chip th={th} tone="ink" size={40}>{p.label}</Chip>
        </span>
      </div>
      {Array.from({length: count}, (_, i) => {
        const pp = pop(f, a + i * 1.3);
        if (pp.opacity <= 0) return null;
        const tone = toneOf(i);
        return (
          <div key={i} style={{position: 'absolute', left: (i % cols) * (w + 18), top: 236 + Math.floor(i / cols) * 132, opacity: pp.opacity, transform: `scale(${pp.scale}) rotate(${((i * 37) % 5) - 2}deg)`}}>
            {i % 3 === 0 ? <Sfx name="tick" t={f - (a + i * 1.3)} /> : null}
            <Card th={th} w={w} h={110} pad={16} radius={16}>
              <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
                <span style={{width: 24, height: 24, borderRadius: 24, background: th.tone[tone].fill}} />
                <span style={{flex: 1, height: 11, borderRadius: 11, background: th.hair}} />
              </div>
              <div style={{height: 11, width: '70%', borderRadius: 11, background: th.hair, marginTop: 18}} />
            </Card>
          </div>
        );
      })}
      <div style={{position: 'absolute', left: 0, top: 236 + rows * 132 + 16, display: 'flex', flexWrap: 'wrap', gap: 14}}>
        {groups.map((g, k) => {
          const pp = pop(f, a + count * 1.3 + 4 + k * 4);
          return (
            <span key={k} style={{opacity: pp.opacity, transform: `scale(${pp.scale})`}}>
              <Chip th={th} tone="line" size={30}>
                <span style={{display: 'inline-block', width: 18, height: 18, borderRadius: 18, background: th.tone[g.tone ?? 'ink'].fill, marginRight: 10}} />
                {`${g.n} ${g.label}`}
              </Chip>
            </span>
          );
        })}
      </div>
    </>
  );
};

// versus: what people assume, small and grey, against what is true, large and coloured.
// a: {kicker, text} · b: {kicker, text, tone?} · strikeAt · bAt · stamp · stampAt
const Versus: React.FC<X> = ({f, at, th, p}) => {
  const bAt = at(p.bAt, 26);
  const strike = p.strikeAt === undefined ? 0 : ease(f, at(p.strikeAt), 7);
  return (
    <>
      <Pop f={f} at={3} x={0} y={0}>
        <Kicker color={th.sub} size={20}>{p.a.kicker}</Kicker>
        <div style={{position: 'relative', marginTop: 16, marginLeft: -MARGIN}}>
          <Slab th={th} tone="steel" w={MARGIN + 560} h={104} depth={10} style={{borderRadius: '0 14px 14px 0', display: 'flex', alignItems: 'center', paddingLeft: MARGIN + 6, fontSize: 40, letterSpacing: -1}}>
            {p.a.text}
          </Slab>
          {strike > 0 ? <div style={{position: 'absolute', left: MARGIN - 12, top: 46, width: 540 * strike, height: 7, borderRadius: 7, background: th.tone.accent.fill, transform: 'rotate(-1.5deg)'}} /> : null}
          {strike > 0 ? <Sfx name="swish" t={f - at(p.strikeAt)} /> : null}
        </div>
      </Pop>
      {f < bAt ? (
        <div style={{position: 'absolute', left: 0, top: 270, opacity: ease(f, 8, 8)}}>
          <Kicker color={th.sub} size={20}>{p.b.kicker}</Kicker>
          <div style={{marginTop: 16, marginLeft: -MARGIN, width: MARGIN + 810, height: 280, boxSizing: 'border-box', border: `4px dashed ${th.sub}`, borderLeft: 'none', borderRadius: '0 18px 18px 0', opacity: 0.45}} />
        </div>
      ) : null}
      <Pop f={f} at={bAt} x={0} y={270} sound="thump">
        <Kicker color={th.sub} size={20}>{p.b.kicker}</Kicker>
        <div style={{marginTop: 16, marginLeft: -MARGIN}}>
          <Slab th={th} tone={p.b.tone ?? 'accent'} w={MARGIN + 810} h={280} depth={20} style={{borderRadius: '0 18px 18px 0', display: 'flex', alignItems: 'center', paddingLeft: MARGIN + 6, paddingRight: 30, fontSize: 74, lineHeight: 1.05, letterSpacing: -3}}>
            {p.b.text}
          </Slab>
        </div>
      </Pop>
      {p.stamp ? <Stamp th={th} f={f} at={at(p.stampAt, bAt + 10)} x={520} y={222} text={p.stamp} tone="ink" rot={5} size={44} /> : null}
      <Confetti f={f} at={bAt + 1} x={420} y={450} colors={dots(th)} seed="vs" />
    </>
  );
};

// doc: a record, a quote, a note. A tilted sheet with a typed header, a few rows, one row marked, a stamp.
// title · sub · rows: [[key, value]] · hiRow · hiAt · stamp · stampAt · stampTone
const Doc: React.FC<X> = ({f, at, th, p}) => {
  const hiAt = at(p.hiAt, 20);
  const rows = p.rows as [string, string][];
  return (
    <>
      <Pop f={f} at={3} x={30} y={20} rot={-2.5}>
        <Card th={th} w={820} pad={48} style={{background: '#FBF8F0'}}>
          <div style={{fontFamily: mono, fontWeight: 700, fontSize: 34, letterSpacing: 3, textTransform: 'uppercase'}}>{p.title}</div>
          {p.sub ? <div style={{fontFamily: mono, fontSize: 23, color: th.sub, marginTop: 8}}>{p.sub}</div> : null}
          <div style={{height: 3, background: th.cardInk, margin: '20px 0 16px'}} />
          {rows.map(([k, v], i) => {
            const on = p.hiRow === i ? ease(f, hiAt, 6) : 0;
            return (
              <div key={i} style={{display: 'flex', alignItems: 'baseline', gap: 26, padding: '18px 14px', margin: '0 -14px', borderRadius: 12, background: `rgba(27,94,247,${0.13 * on})`, opacity: ease(f, 8 + i * 4, 6)}}>
                <span style={{fontFamily: mono, fontSize: 23, color: th.sub, width: 120, flexShrink: 0}}>{k}</span>
                <span style={{fontFamily: body, fontWeight: 700, fontSize: 50, letterSpacing: -1.6, color: on > 0.5 ? th.tone.accent.fill : th.cardInk}}>{v}</span>
              </div>
            );
          })}
          <div style={{height: p.stamp ? 120 : 10}} />
        </Card>
      </Pop>
      {p.stamp ? <Stamp th={th} f={f} at={at(p.stampAt, hiAt + 12)} x={p.stampX ?? 330} y={176 + rows.length * 100 + (p.sub ? 34 : 0)} text={p.stamp} tone={p.stampTone ?? 'accent'} rot={-5} size={44} /> : null}
      {p.stamp ? <Confetti f={f} at={at(p.stampAt, hiAt + 12) + 1} x={560} y={230 + rows.length * 100} colors={dots(th)} seed="doc" /> : null}
    </>
  );
};

// kpis: two or three numbers side by side, each rolling to its value; a loop can mark the one that matters.
// tiles: [{label, value, prefix?, suffix?, decimals?, tone?, at?}] · loop · loopAt · foot · footAt
const Kpis: React.FC<X> = ({f, at, th, p}) => {
  const tiles = p.tiles as any[];
  const n = tiles.length;
  const w = (STAGE.w - (n - 1) * 30) / n;
  const h = n > 2 ? 380 : 450;
  const top = p.kicker ? 100 : 30;
  return (
    <>
      {p.kicker ? (
        <Pop f={f} at={2} x={0} y={0} rot={-2}>
          <Chip th={th} tone="line" size={32}>
            <span style={{display: 'inline-block', width: 16, height: 16, borderRadius: 16, background: th.tone.accent.fill, marginRight: 12}} />
            {p.kicker}
          </Chip>
        </Pop>
      ) : null}
      {tiles.map((t, i) => {
        const a = at(t.at, 6 + i * 9);
        const live = f >= a;
        return (
          <Pop key={i} f={f} at={3 + i * 4} x={i * (w + 30)} y={top} rot={i % 2 ? 1.5 : -1.5}>
            <Card th={th} w={w} h={h} pad={32}>
              <Kicker color={th.sub} size={n > 2 ? 19 : 24}>{t.label}</Kicker>
              <div style={{fontFamily: body, fontWeight: 900, fontSize: n > 2 ? 110 : 172, letterSpacing: n > 2 ? -5 : -9, lineHeight: 1, marginTop: n > 2 ? 70 : 78, color: t.tone ? th.tone[t.tone as Tone].deep : th.cardInk}}>
                {live ? <Roll f={f} at={a} to={t.value} from={t.from ?? 0} prefix={t.prefix} suffix={t.suffix} decimals={t.decimals ?? 0} dur={11} /> : <span style={{opacity: 0.13}}>—</span>}
              </div>
              {t.sub ? <div style={{fontFamily: body, fontWeight: 600, fontSize: 27, color: th.sub, marginTop: 30}}>{t.sub}</div> : null}
            </Card>
          </Pop>
        );
      })}
      {p.loop !== undefined ? <Loop f={f} at={at(p.loopAt, 40)} x={p.loop * (w + 30) + 8} y={top + 84} w={w - 30} h={204} color={th.tone.ink.fill} stroke={9} /> : null}
      {p.loop !== undefined ? <Confetti f={f} at={at(p.loopAt, 40) + 8} x={p.loop * (w + 30) + w / 2} y={top + h / 2} colors={dots(th)} seed="kp" /> : null}
      {p.foot ? <div style={{position: 'absolute', left: 0, top: top + h + 50, width: STAGE.w, fontFamily: body, fontWeight: 600, fontSize: 27, lineHeight: 1.3, color: th.sub, opacity: ease(f, at(p.footAt, 20), 8)}}>{p.foot}</div> : null}
    </>
  );
};

// slope: two points in time, one line per measure. Only real end values; nothing is drawn between them.
// left · right · series: [{name, from, to, tone, label, at?}] · foot
const Slope: React.FC<X> = ({f, at, th, p}) => {
  const series = p.series as any[];
  const vals = series.flatMap((s) => [s.from, s.to]);
  const lo = Math.min(...vals);
  const hi = Math.max(...vals);
  const xL = 110;
  const xR = 520;
  const yOf = (v: number) => 420 - ((v - lo) / (hi - lo || 1)) * 300;
  return (
    <>
      <Pop f={f} at={2} x={0} y={0} sound={null}>
        <Card th={th} w={STAGE.w} h={600} pad={0}>
          <svg width={STAGE.w} height={600} style={{position: 'absolute', left: 0, top: 0}}>
            {[xL, xR].map((x) => (
              <line key={x} x1={x} y1={70} x2={x} y2={480} stroke={th.cardInk} strokeOpacity={0.18} strokeWidth={3} strokeDasharray="4 10" />
            ))}
            {series.map((s, i) => {
              const u = inOut(f, at(s.at, 8 + i * 12), 14);
              const c = th.tone[s.tone as Tone].fill;
              const x2 = xL + (xR - xL) * u;
              const y2 = yOf(s.from) + (yOf(s.to) - yOf(s.from)) * u;
              return (
                <g key={i}>
                  {u > 0 ? <line x1={xL} y1={yOf(s.from)} x2={x2} y2={y2} stroke={c} strokeWidth={20} strokeLinecap="round" /> : null}
                  <circle cx={xL} cy={yOf(s.from)} r={15} fill={th.card} stroke={u > 0 ? c : th.cardInk} strokeWidth={8} opacity={ease(f, 8, 6)} />
                  {u > 0 ? <circle cx={x2} cy={y2} r={15} fill={th.card} stroke={c} strokeWidth={8} /> : null}
                </g>
              );
            })}
          </svg>
          {[[xL, p.left], [xR, p.right]].map(([x, label]) => (
            <div key={String(label)} style={{position: 'absolute', left: Number(x) - 100, top: 506, width: 200, textAlign: 'center'}}>
              <Kicker color={th.cardInk} size={22}>{label}</Kicker>
            </div>
          ))}
        </Card>
      </Pop>
      {series.map((s, i) => {
        const a = at(s.at, 8 + i * 12) + 12;
        return (
          <Pop key={i} f={f} at={a} x={xR + 44} y={yOf(s.to) - 44}>
            <div style={{fontFamily: body, color: th.cardInk, whiteSpace: 'nowrap'}}>
              <div style={{fontWeight: 900, fontSize: 68, letterSpacing: -3, lineHeight: 1, color: th.tone[s.tone as Tone].deep}}>{s.label}</div>
              <div style={{fontWeight: 700, fontSize: 23, marginTop: 4}}>{s.name}</div>
            </div>
          </Pop>
        );
      })}
      {p.foot ? <div style={{position: 'absolute', left: 0, top: 632, width: STAGE.w, fontFamily: body, fontWeight: 600, fontSize: 24, color: th.sub, opacity: ease(f, 30, 8)}}>{p.foot}</div> : null}
    </>
  );
};

// typing: a form being filled in, one field per cue.
// chip · fields: [{label, text, at}]
const Typing: React.FC<X> = ({f, at, th, p}) => {
  const fields = p.fields as any[];
  return (
    <>
      <Pop f={f} at={3} x={10} y={50} rot={-1}>
        <Card th={th} w={870} pad={44}>
          {fields.map((fl, i) => {
            const a = at(fl.at, 10 + i * 18);
            const active = f >= a && (i === fields.length - 1 || f < at(fields[i + 1].at, 10 + (i + 1) * 18));
            return (
              <div key={i} style={{marginBottom: i < fields.length - 1 ? 34 : 0}}>
                <div style={{fontFamily: body, fontWeight: 700, fontSize: 27, color: th.sub, marginBottom: 12}}>{fl.label}</div>
                <div style={{border: `3px solid ${active ? th.tone.accent.fill : th.hair}`, borderRadius: 16, padding: '26px 28px', minHeight: 66, fontFamily: body, fontWeight: 700, fontSize: 52, letterSpacing: -1.6}}>
                  <Typed f={f} at={a} text={fl.text} />
                </div>
              </div>
            );
          })}
        </Card>
      </Pop>
      {p.chip ? (
        <Pop f={f} at={1} x={540} y={0} rot={4} z={5}>
          <Chip th={th} tone="line" size={38}>{p.chip}</Chip>
        </Pop>
      ) : null}
    </>
  );
};

// checks: steps or a short list; each row arrives on its cue and ticks itself.
// items: [{text, at}] · chip
const Checks: React.FC<X> = ({f, at, th, p}) => (
  <>
    {p.chip ? (
      <Pop f={f} at={2} x={560} y={0} rot={5} z={5}>
        <Chip th={th} tone="line" size={36}>
          <span style={{display: 'inline-block', width: 18, height: 18, borderRadius: 18, background: th.tone.accent.fill, marginRight: 12}} />
          {p.chip}
        </Chip>
      </Pop>
    ) : null}
    {(p.items as any[]).map((it, i) => {
      const a = at(it.at, 6 + i * 16);
      const tick = ease(f, a + 3, 6);
      return (
        <Pop key={i} f={f} at={4 + i * 4} x={i % 2 ? 26 : 0} y={(p.chip ? 110 : 20) + i * 210} rot={i % 2 ? 1 : -1}>
          <Card th={th} w={850} h={176} pad={34} style={{display: 'flex', alignItems: 'center', gap: 28}}>
            <span style={{width: 84, height: 84, borderRadius: 22, background: tick > 0 ? th.tone.accent.fill : th.card, border: `4px solid ${tick > 0 ? th.tone.accent.fill : th.cardInk}`, boxSizing: 'border-box', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
              <svg width="54" height="54" viewBox="0 0 40 40">
                <path d="M8 21 L17 30 L33 11" fill="none" stroke="#FFFFFF" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" strokeDasharray="42" strokeDashoffset={42 * (1 - tick)} />
              </svg>
            </span>
            {f >= a ? <Sfx name="pop" t={f - a} /> : null}
            {f >= a ? (
              <span style={{fontFamily: body, fontWeight: 800, fontSize: 50, letterSpacing: -1.8, lineHeight: 1.08, opacity: ease(f, a, 5)}}>{it.text}</span>
            ) : (
              <span style={{flex: 1}}>
                <span style={{display: 'block', height: 16, width: '82%', borderRadius: 16, background: th.hair}} />
                <span style={{display: 'block', height: 16, width: '54%', borderRadius: 16, background: th.hair, marginTop: 18}} />
              </span>
            )}
          </Card>
        </Pop>
      );
    })}
  </>
);

// save: the save-and-send ask. A bookmark fills on its word, a paper plane leaves on its word, a friend types a line.
// saveAt · sendAt · quote · quoteAt
const Save: React.FC<X> = ({f, at, th, p}) => {
  const sAt = at(p.saveAt, 6);
  const fly = inOut(f, at(p.sendAt, 30), 22);
  const fill = ease(f, sAt, 5);
  const acc = th.tone.accent.fill;
  return (
    <>
      <Pop f={f} at={2} x={40} y={10}>
        <svg width="190" height="250" viewBox="0 0 190 250" style={{overflow: 'visible', transform: `scale(${1 + 0.12 * Math.sin(Math.PI * Math.min(1, Math.max(0, (f - sAt) / 8)))})`}}>
          <path d="M20 14 H170 V236 L95 180 L20 236 Z" fill={fill > 0 ? acc : 'none'} fillOpacity={fill} stroke={th.ink} strokeWidth="14" strokeLinejoin="round" />
        </svg>
      </Pop>
      {fill > 0 ? <Sfx name="pop" t={f - sAt} /> : null}
      <Confetti f={f} at={sAt + 1} x={135} y={130} colors={dots(th)} seed="sv" />
      <Pop f={f} at={sAt + 4} x={64} y={290} sound={null}>
        <Chip th={th} tone="ink" size={28}>Saved</Chip>
      </Pop>
      <Pop f={f} at={6} x={470 + 330 * fly} y={70 - 250 * fly} sound={null}>
        <svg width="210" height="190" viewBox="0 0 210 190" style={{transform: `rotate(${-8 - 14 * fly}deg)`, opacity: 1 - Math.max(0, fly - 0.75) * 4}}>
          <path d="M12 96 L196 14 L150 172 L98 122 Z M98 122 L196 14 M98 122 L92 168 L120 142" fill={th.card} stroke={th.ink} strokeWidth="12" strokeLinejoin="round" strokeLinecap="round" />
        </svg>
      </Pop>
      {fly > 0 ? <Sfx name="whoosh" t={f - at(p.sendAt, 30)} /> : null}
      {p.quote ? (
        <Pop f={f} at={at(p.quoteAt, 40)} x={40} y={440}>
          <div style={{display: 'flex', alignItems: 'center', gap: 26}}>
            <span style={{width: 124, height: 124, borderRadius: 124, background: th.card, border: `6px solid ${acc}`, boxSizing: 'border-box', display: 'inline-flex', alignItems: 'flex-end', justifyContent: 'center', overflow: 'hidden', boxShadow: `0 16px 30px ${th.shadow}`}}>
              <svg width="96" height="100" viewBox="0 0 96 100">
                <circle cx="48" cy="36" r="22" fill={th.cardInk} />
                <path d="M6 104 C6 70 90 70 90 104 Z" fill={th.cardInk} />
              </svg>
            </span>
            <Card th={th} w={620} pad={28} radius={26} style={{fontWeight: 800, fontSize: 40, letterSpacing: -1.2, lineHeight: 1.12}}>
              “<Typed f={f} at={at(p.quoteAt, 40) + 3} text={p.quote} cps={30} />”
            </Card>
          </div>
        </Pop>
      ) : null}
    </>
  );
};

// comment: the keyword ask. Proof cards, one big button with the word, the word typed into a comment field and sent.
// keyword · promise · cards: [{kicker, big}] · typeAt · sendAt
const Comment: React.FC<X> = ({f, at, th, p}) => {
  const tAt = at(p.typeAt, 14);
  const sAt = at(p.sendAt, tAt + 24);
  const sent = f >= sAt;
  const cards = (p.cards ?? []) as {kicker: string; big: string}[];
  const acc = th.tone.accent;
  return (
    <>
      {cards.map((c, i) => (
        <Pop key={i} f={f} at={2 + i * 3} x={10 + i * 285} y={i === 1 ? 6 : 0} rot={[-6, 2, 8][i % 3]} z={i === 1 ? 2 : 1}>
          <Card th={th} w={290} h={176} pad={22} line={i === 1 ? acc.fill : undefined}>
            <Kicker color={th.sub} size={15}>{c.kicker}</Kicker>
            <div style={{fontWeight: 900, fontSize: 58, letterSpacing: -2.4, lineHeight: 1, marginTop: 20, color: i === 0 ? acc.deep : th.cardInk}}>{c.big}</div>
          </Card>
        </Pop>
      ))}
      <Pop f={f} at={8} x={110} y={cards.length ? 200 : 60} rot={-2} sound="thump" z={4}>
        <Slab th={th} tone="accent" w={680} h={236} depth={24} radius={30} style={{display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: display, fontWeight: 400, fontSize: 210, letterSpacing: 8, lineHeight: 1, paddingTop: 14}}>
          {p.keyword}
        </Slab>
      </Pop>
      <Confetti f={f} at={9} x={450} y={320} colors={dots(th)} n={18} seed="cm" spread={1.3} />
      <Pop f={f} at={tAt - 6} x={40} y={cards.length ? 520 : 380} sound={null}>
        <Card th={th} w={820} h={108} pad={0} radius={54} style={{display: 'flex', alignItems: 'center', padding: '0 14px 0 20px', gap: 20}}>
          <span style={{width: 62, height: 62, borderRadius: 62, background: th.hair, flexShrink: 0}} />
          <span style={{flex: 1, fontWeight: 800, fontSize: 40, letterSpacing: 1}}>
            <Typed f={f} at={tAt} text={p.keyword} cps={18} />
          </span>
          <span style={{width: 78, height: 78, borderRadius: 78, background: sent ? th.cardInk : acc.fill, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
            <svg width="40" height="40" viewBox="0 0 40 40">
              <path d={sent ? 'M9 21 L17 29 L32 12' : 'M20 31 V10 M11 18 L20 9 L29 18'} fill="none" stroke="#FFFFFF" strokeWidth="5.5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </span>
        </Card>
      </Pop>
      <Cursor f={f} pts={[{x: 560, y: 760, f: tAt + 6}, {x: 806, y: (cards.length ? 520 : 380) + 62, f: sAt - 2}]} clicks={[sAt]} />
      {sent ? (
        <div style={{position: 'absolute', left: 44, top: (cards.length ? 520 : 380) + 134, display: 'flex', gap: 16, alignItems: 'center'}}>
          <Sfx name="ding" t={f - sAt} />
          <span style={{opacity: pop(f, sAt + 3).opacity, transform: `scale(${pop(f, sAt + 3).scale})`}}>
            <Chip th={th} tone="accent" size={28}>{p.promise}</Chip>
          </span>
          <span style={{opacity: pop(f, sAt + 7).opacity, transform: `scale(${pop(f, sAt + 7).scale})`}}>
            <Chip th={th} tone="ink" size={28}>DM</Chip>
          </span>
        </div>
      ) : null}
    </>
  );
};

export const EXHIBITS: Record<string, React.FC<X>> = {bars: Bars, tiles: Tiles, versus: Versus, doc: Doc, kpis: Kpis, slope: Slope, typing: Typing, checks: Checks, save: Save, comment: Comment};
