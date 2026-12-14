import React from 'react';
import {Composition, AbsoluteFill, Sequence, staticFile} from 'remotion';
import {SmashCount} from '@/components/remocn/smash-count';
import {CaptionWordPop} from '@/components/remocn/caption-word-pop';
import caps from './caps.json';
const font = `@font-face{font-family:'HindiBold';src:url(${staticFile('hil.ttf')});unicode-range:U+0000-024F;}
@font-face{font-family:'HindiBold';src:url(${staticFile('hi.ttf')});}`;
const Test: React.FC = () => (
  <AbsoluteFill style={{background:'#0f3d3e'}}>
    <style>{font}</style>
    <Sequence durationInFrames={90}>
      <SmashCount value={1444} label="संगमरमर के खंभे" accent="#f5c542" fontFamily="HindiBold" />
    </Sequence>
    <Sequence from={90}>
      <AbsoluteFill style={{justifyContent:'flex-end',paddingBottom:340}}>
        <CaptionWordPop captions={caps as any} fontSize={96} color="#ffffff" />
      </AbsoluteFill>
    </Sequence>
  </AbsoluteFill>
);
export const Root: React.FC = () => <Composition id="Test" component={Test} durationInFrames={90+200} fps={30} width={1080} height={1920}/>;
