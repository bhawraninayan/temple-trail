import React from 'react';
import {AbsoluteFill, Sequence, Img, Audio, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig, Easing} from 'remotion';
import {LumenCount} from '@/components/remocn/lumen-count';
import {CaptionWordPop} from '@/components/remocn/caption-word-pop';
import {Drift} from '@/components/remocn/drift';
import caps from './caps6.json';

const FONT = `@font-face{font-family:'HindiBold';src:url(${staticFile('hil.ttf')});unicode-range:U+0000-024F,U+20B9;}
@font-face{font-family:'HindiBold';src:url(${staticFile('hi.ttf')});}`;
const GOLD = '#f5c542';
const f0 = () => useCurrentFrame();
const sec = (s: number) => Math.round(s * 30);
const S = [0, 4.9, 7.3, 14.03, 18.29, 23.95, 28.51, 33.56].map(sec);

// Real photo, filling the 9:16 frame: blurred copy behind, sharp photo panning/zooming on top.
const Photo: React.FC<{src: string; from?: [number, number, number]; to?: [number, number, number]; dark?: number}> = ({src, from = [0.5, 0.5, 1.0], to = [0.5, 0.5, 1.15], dark = 0.35}) => {
  const f = useCurrentFrame(); const {durationInFrames: d} = useVideoConfig();
  const p = interpolate(f, [0, d], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)});
  const x = from[0] + (to[0] - from[0]) * p, y = from[1] + (to[1] - from[1]) * p, z = from[2] + (to[2] - from[2]) * p;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <Img src={staticFile(src)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(40px) brightness(0.5)', transform: 'scale(1.2)'}} />
      <Img src={staticFile(src)} style={{position: 'absolute', height: '100%', width: 'auto', left: '50%', top: 0,
        transformOrigin: `${x * 100}% ${y * 100}%`, transform: `translateX(-${x * 100}%) scale(${z})`}} />
      <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(0,0,0,${dark}) 0%, rgba(0,0,0,${dark * 0.3}) 40%, rgba(0,0,0,${dark + 0.25}) 100%)`}} />
    </AbsoluteFill>
  );
};

const Pop: React.FC<{children: React.ReactNode; at?: number; style?: React.CSSProperties}> = ({children, at = 0, style}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const s = spring({frame: f - at, fps, config: {damping: 11, stiffness: 160}});
  return <div style={{transform: `scale(${0.4 + 0.6 * s})`, opacity: Math.min(1, s * 1.5), ...style}}>{children}</div>;
};

const Label: React.FC<{top: string; sub?: string; y?: number; at?: number}> = ({top, sub, y = 260, at = 4}) => (
  <AbsoluteFill style={{alignItems: 'center', top: y}}>
    <Pop at={at} style={{textAlign: 'center'}}>
      <div style={{display: 'inline-block', background: 'rgba(0,0,0,0.55)', border: `4px solid ${GOLD}`, borderRadius: 26, padding: '18px 40px',
        fontSize: 78, color: '#fff', lineHeight: 1.25}}>{top}</div>
      {sub && <div style={{marginTop: 18, fontSize: 52, color: GOLD, textShadow: '0 4px 18px #000'}}>{sub}</div>}
    </Pop>
  </AbsoluteFill>
);

const Arrows: React.FC = () => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const dirs = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      {dirs.map(([dx, dy], i) => {
        const s = spring({frame: f - 12 - i * 7, fps, config: {damping: 14}});
        const dist = 330 - 140 * s; const rot = Math.atan2(-dy, -dx) * 180 / Math.PI;
        return <div key={i} style={{position: 'absolute', fontSize: 150, color: GOLD, opacity: s, textShadow: '0 0 30px rgba(0,0,0,.8)',
          transform: `translate(${dx * dist}px, ${dy * dist}px) rotate(${rot}deg)`}}>&#10148;</div>;
      })}
      <Pop at={40}><div style={{fontSize: 170, color: '#fff', textShadow: '0 6px 30px #000'}}>सब</div></Pop>
    </AbsoluteFill>
  );
};

export const Reel6: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: 'HindiBold'}}>
      <style>{FONT}</style>
      <Audio src={staticFile('r6mix.wav')} />

      {/* 1. Hook: 1,00,000+ plates a day, counter smashes up over the real langar hall */}
      <Sequence from={S[0]} durationInFrames={S[1] - S[0]}>
        <Photo src="langar2.jpg" from={[0.45, 0.6, 1.25]} to={[0.5, 0.6, 1.05]} dark={0.55} />
        <AbsoluteFill style={{top: -260}}>
          <div style={{position: 'absolute', top: 420, left: 60, right: 60, textAlign: 'center', fontSize: 68, color: '#fff', lineHeight: 1.3, textShadow: '0 4px 24px #000', opacity: interpolate(f0(), [0, 2], [0.0, 1])}}>ये रसोई रोज़ कितने<br />लोगों को खिलाती है?</div>
          <LumenCount value={100000} from={0} suffix="+" eyebrow="हर दिन" label="मुफ़्त थालियाँ" countFrames={100} accent={GOLD} ink="#ffffff" background="transparent" fontFamily="HindiBold" grain={false} />
        </AbsoluteFill>
      </Sequence>

      {/* 1b. Payoff: ₹0 */}
      <Sequence from={S[1]} durationInFrames={S[2] - S[1]}>
        <Photo src="langar1.jpg" from={[0.5, 0.65, 1.1]} to={[0.45, 0.7, 1.3]} dark={0.6} />
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', top: -160}}>
          <Pop at={2}><div style={{fontSize: 330, color: GOLD, textShadow: '0 10px 50px #000', lineHeight: 1}}>&#8377;0</div></Pop>
          <Pop at={16}><div style={{fontSize: 64, color: '#fff', marginTop: 20, textShadow: '0 4px 20px #000'}}>एक रुपया भी नहीं</div></Pop>
        </AbsoluteFill>
      </Sequence>

      {/* 2. The place */}
      <Sequence from={S[2]} durationInFrames={S[3] - S[2]}>
        <Drift grow={0.04}><Photo src="day.jpg" from={[0.15, 0.5, 1.0]} to={[0.6, 0.5, 1.05]} dark={0.3} /></Drift>
        <Label top="हरमंदिर साहिब" sub="स्वर्ण मंदिर • अमृतसर" at={6} />
      </Sequence>

      {/* 3. Everyone in one row */}
      <Sequence from={S[3]} durationInFrames={S[4] - S[3]}>
        <Photo src="langar2.jpg" from={[0.35, 0.65, 1.0]} to={[0.5, 0.7, 1.35]} dark={0.35} />
        <Label top="राजा हो या मज़दूर" sub="सब एक कतार में" at={4} />
      </Sequence>

      {/* 4. Gold, 1830 */}
      <Sequence from={S[4]} durationInFrames={S[5] - S[4]}>
        <Photo src="day.jpg" from={[0.55, 0.45, 1.05]} to={[0.6, 0.4, 1.5]} dark={0.3} />
        <AbsoluteFill style={{alignItems: 'center', top: 230}}>
          <Pop at={sec(20.9 - 18.29)}><div style={{fontSize: 240, color: GOLD, textShadow: '0 10px 40px #000', lineHeight: 1}}>1830</div></Pop>
          <Pop at={sec(19.44 - 18.29)}><div style={{fontSize: 58, color: '#fff', marginTop: 16, textShadow: '0 4px 18px #000', textAlign: 'center'}}>महाराजा रणजीत सिंह<br />ने चढ़वाई सोने की परत</div></Pop>
        </AbsoluteFill>
      </Sequence>

      {/* 5. Four doors: open from all four directions */}
      <Sequence from={S[5]} durationInFrames={S[6] - S[5]}>
        <Photo src="day.jpg" from={[0.5, 0.5, 1.0]} to={[0.5, 0.5, 1.1]} dark={0.55} />
        <Arrows />
        <Label top="4 दरवाज़े" sub="चारों दिशाओं से खुला" y={180} at={10} />
      </Sequence>

      {/* 6. CTA */}
      <Sequence from={S[6]} durationInFrames={S[7] - S[6]}>
        <Drift grow={0.05}><Photo src="langar1.jpg" from={[0.5, 0.6, 1.0]} to={[0.5, 0.6, 1.1]} dark={0.55} /></Drift>
        <AbsoluteFill style={{alignItems: 'center', top: 240}}>
          <Pop at={4}><div style={{fontSize: 70, color: '#fff', textAlign: 'center', background: 'rgba(0,0,0,.55)', borderRadius: 28, padding: '22px 40px', border: `4px solid ${GOLD}`}}>आपने यहाँ लंगर खाया है?<br /><span style={{color: GOLD}}>कमेंट में बताओ</span></div></Pop>
          <Pop at={sec(32.3 - 28.51)}><div style={{marginTop: 40, fontSize: 74, color: '#000', background: GOLD, borderRadius: 60, padding: '16px 50px'}}>फॉलो करो • अगला मंदिर</div></Pop>
        </AbsoluteFill>
        <div style={{position: 'absolute', bottom: 40, left: 0, right: 0, textAlign: 'center', fontSize: 26, color: 'rgba(255,255,255,.75)', fontFamily: 'HindiBold'}}>Photos: Wikimedia Commons</div>
      </Sequence>

      {/* Word-by-word captions, synced to the voice */}
      <AbsoluteFill style={{justifyContent: 'flex-end', paddingBottom: 300}}>
        <CaptionWordPop captions={caps as any} fontSize={112} color="#ffffff" />
      </AbsoluteFill>

      {/* Handle + progress bar */}
      <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', fontSize: 34, color: 'rgba(255,255,255,.85)'}}>@the.temple.trail</div>
      <div style={{position: 'absolute', top: 0, left: 0, height: 12, width: `${(f / S[7]) * 100}%`, background: GOLD}} />
    </AbsoluteFill>
  );
};
