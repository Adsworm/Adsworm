import {Composition} from 'remotion';
import './fonts';
import {Reel} from './Reel';
import {H, W} from './theme';
import {timeline} from './time';

export const Root: React.FC = () => (
  <Composition id="Exhibit" component={Reel} width={W} height={H} fps={timeline.fps} durationInFrames={timeline.frames} defaultProps={{withAudio: true, showSafeZones: false}} />
);
