import React from 'react';
import {AbsoluteFill, Html5Audio, staticFile, useCurrentFrame} from 'remotion';
import {EXHIBITS} from './exhibits';
import {Axis, Caption, Ghost, Header, Paper, SafeZones, Wipe} from './frame';
import {SfxOn} from './Sfx';
import {STAGE, THEMES} from './theme';
import {beatIndexAt, cueFor, timeline} from './time';

// One beat on screen at a time: its exhibit on the stage, its words on the caption line. Cuts are hard; a beat
// marked `wipe` gets the title-stack whip over its cut.
export const Reel: React.FC<{withAudio: boolean; showSafeZones: boolean}> = ({withAudio, showSafeZones}) => {
  const frame = useCurrentFrame();
  const th = THEMES[timeline.theme ?? 'paper'];
  const i = beatIndexAt(frame);
  const beat = timeline.beats[i];
  const f = frame - beat.from;
  const Exhibit = EXHIBITS[beat.exhibit.type];
  return (
    <SfxOn.Provider value={withAudio}>
      <AbsoluteFill>
        <Paper th={th} />
        <Ghost th={th} n={i + 1} f={f} />
        <Header th={th} label={beat.label} n={i + 1} f={f} />
        <div key={beat.id} style={{position: 'absolute', left: STAGE.x, top: STAGE.y, width: STAGE.w, height: STAGE.h}}>
          {Exhibit ? <Exhibit f={f} at={cueFor(beat)} th={th} p={beat.exhibit} beat={beat} /> : null}
        </div>
        <Caption th={th} beat={beat} frame={frame} />
        <Axis th={th} i={i} frame={frame} />
        <Wipe th={th} frame={frame} />
        {withAudio ? <Html5Audio src={staticFile('voice.wav')} /> : null}
        {showSafeZones ? <SafeZones /> : null}
      </AbsoluteFill>
    </SfxOn.Provider>
  );
};
