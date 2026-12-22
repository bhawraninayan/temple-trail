import React from 'react';
import {Composition} from 'remotion';
import {Reel6} from './Reel6';
import {Reel10, R10_FRAMES} from './Reel10';
import {Reel11, R11_FRAMES} from './Reel11';
import {Reel12, R12_FRAMES} from './Reel12';
import {Story} from './Story';
import {ShortReel} from './Short';
export const Root: React.FC = () => <>
  <Composition id="Reel6" component={Reel6} durationInFrames={1007} fps={30} width={1080} height={1920}/>
  <Composition id="Reel10" component={Reel10} durationInFrames={R10_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="Reel11" component={Reel11} durationInFrames={R11_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="Reel12" component={Reel12} durationInFrames={R12_FRAMES} fps={30} width={1080} height={1920}/>
  <Composition id="Story" component={Story} durationInFrames={1} fps={30} width={1080} height={1920}/>
  <Composition id="Short" component={ShortReel as any} durationInFrames={450} fps={30} width={1080} height={1920}
    defaultProps={{id: '', audio: '', dur: 450, caps: [], scenes: []}} calculateMetadata={({props}: any) => ({durationInFrames: props.dur})}/>
</>;
