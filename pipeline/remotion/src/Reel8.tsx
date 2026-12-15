import React from 'react';
import {AbsoluteFill, Sequence, Img, Audio, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig, Easing} from 'remotion';
import {LumenCount} from '@/components/remocn/lumen-count';
import {CaptionWordPop} from '@/components/remocn/caption-word-pop';
import {Drift} from '@/components/remocn/drift';
import caps from './caps8.json';

const FONT = `@font-face{font-family:'HindiBold';src:url(${staticFile('hil.ttf')});unicode-range:U+0000-024F,U+20B9;}
@font-face{font-family:'HindiBold';src:url(${staticFile('hi.ttf')});}`;
const GOLD = '#f5c542';
const f0 = () => useCurrentFrame();
const sec = (s: number) => Math.round(s * 30);
const S = [0, 4.85, 8.1, 11.3, 13.55, 18.2, 20.7, 27.0, 34.78].map(sec);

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


export const Reel8: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: 'HindiBold'}}>
      <style>{FONT}</style>
      <Audio src={staticFile('r8mix.wav')} />

      {/* 0. Hook: the temple standing in flood debris, question on frame 1 */}
      <Sequence from={S[0]} durationInFrames={S[1] - S[0]}>
        <Photo src="after.jpg" from={[0.57, 0.55, 1.35]} to={[0.57, 0.5, 1.1]} dark={0.5} />
        <div style={{position: 'absolute', top: 250, left: 50, right: 50, textAlign: 'center', fontSize: 82, color: '#fff', lineHeight: 1.3, textShadow: '0 4px 24px #000'}}>बाढ़ में सब तबाह हो गया<br /><span style={{color: GOLD}}>ये मंदिर कैसे बचा?</span></div>
        <Label top="केदारनाथ • जून 2013" y={1180} at={sec(1.6)} />
      </Sequence>

      {/* 1. "par ye mandir khada raha": temple top, rock hidden below */}
      <Sequence from={S[1]} durationInFrames={S[2] - S[1]}>
        <Photo src="bhim1.jpg" from={[0.34, 0.12, 1.0]} to={[0.34, 0.3, 1.0]} dark={0.35} />
        <Label top="मंदिर खड़ा रहा" sub="पर कैसे?" y={300} at={sec(6.1 - 4.85)} />
      </Sequence>

      {/* 2. The giant rock */}
      <Sequence from={S[2]} durationInFrames={S[3] - S[2]}>
        <Photo src="bhim1.jpg" from={[0.4, 0.5, 1.0]} to={[0.3, 0.5, 1.12]} dark={0.3} />
        <Label top="एक विशाल चट्टान" sub="मलबे के साथ बहकर आई" y={230} at={2} />
      </Sequence>

      {/* 3. stuck right behind the temple */}
      <Sequence from={S[3]} durationInFrames={S[4] - S[3]}>
        <Photo src="bhim1.jpg" from={[0.3, 0.35, 1.12]} to={[0.34, 0.25, 1.0]} dark={0.3} />
        <Label top="ठीक मंदिर के पीछे" sub="वहीं आकर अटक गई" y={230} at={3} />
      </Sequence>

      {/* 4. shield: temple structure not majorly damaged, debris all around */}
      <Sequence from={S[4]} durationInFrames={S[5] - S[4]}>
        <Drift grow={0.04}><Photo src="after.jpg" from={[0.5, 0.5, 1.0]} to={[0.57, 0.5, 1.25]} dark={0.35} /></Drift>
        <Label top="चट्टान बनी ढाल" y={230} at={3} />
        <AbsoluteFill style={{alignItems: 'center', top: 470}}>
          <Pop at={sec(16.4 - 13.55)}><div style={{fontSize: 60, color: '#000', background: GOLD, borderRadius: 50, padding: '14px 40px'}}>ढाँचे को बड़ा नुकसान नहीं</div></Pop>
        </AbsoluteFill>
        <div style={{position: 'absolute', top: 1760, left: 0, right: 0, textAlign: 'center', fontSize: 30, color: 'rgba(255,255,255,.8)'}}>बाढ़ के बाद का मलबा</div>
      </Sequence>

      {/* 5. Bhim Shila */}
      <Sequence from={S[5]} durationInFrames={S[6] - S[5]}>
        <Photo src="bhim1.jpg" from={[0.5, 0.45, 1.25]} to={[0.5, 0.4, 1.4]} dark={0.3} />
        <Label top="भीम शिला" sub="आज इसकी पूजा होती है" y={230} at={sec(19.3 - 18.2)} />
      </Sequence>

      {/* 6. One number: 3583 m above sea level */}
      <Sequence from={S[6]} durationInFrames={S[7] - S[6]}>
        <Photo src="majestic.jpg" from={[0.5, 0.5, 1.0]} to={[0.5, 0.45, 1.15]} dark={0.55} />
        <AbsoluteFill style={{top: -330}}>
          <LumenCount value={3583} from={0} suffix="" eyebrow="समुद्र तल से ऊँचाई" label="मीटर" countFrames={50} delay={sec(0.9)} accent={GOLD} ink="#ffffff" background="transparent" fontFamily="HindiBold" grain={false} />
        </AbsoluteFill>
        <AbsoluteFill style={{alignItems: 'center', top: 1270}}>
          <Pop at={sec(24.6 - 20.7)}><div style={{fontSize: 60, color: '#000', background: GOLD, borderRadius: 50, padding: '14px 40px', textAlign: 'center'}}>12 ज्योतिर्लिंगों में सबसे ऊँचा</div></Pop>
        </AbsoluteFill>
      </Sequence>

      {/* 7. Share + CTA */}
      <Sequence from={S[7]} durationInFrames={S[8] - S[7]}>
        <Drift grow={0.05}><Photo src="oct14.jpg" from={[0.55, 0.5, 1.0]} to={[0.55, 0.45, 1.12]} dark={0.55} /></Drift>
        <AbsoluteFill style={{alignItems: 'center', top: 220}}>
          <Pop at={3}><div style={{fontSize: 64, color: '#fff', textAlign: 'center', background: 'rgba(0,0,0,.55)', borderRadius: 28, padding: '22px 40px', border: `4px solid ${GOLD}`}}>उस दोस्त को भेजो<br /><span style={{color: GOLD}}>जो केदारनाथ जा रहा है</span></div></Pop>
          <Pop at={sec(30.5 - 27.0)}><div style={{marginTop: 34, fontSize: 60, color: '#fff', textShadow: '0 4px 18px #000'}}>कमेंट करो: हर हर महादेव</div></Pop>
          <Pop at={sec(32.7 - 27.0)}><div style={{marginTop: 34, fontSize: 70, color: '#000', background: GOLD, borderRadius: 60, padding: '16px 50px'}}>फॉलो करो • अगला मंदिर</div></Pop>
        </AbsoluteFill>
      </Sequence>

      <div style={{position: 'absolute', bottom: 36, left: 0, right: 0, textAlign: 'center', fontSize: 24, color: 'rgba(255,255,255,.7)'}}>Photos: Wikimedia Commons (CC BY-SA)</div>

      <AbsoluteFill style={{justifyContent: 'flex-end', paddingBottom: 300}}>
        <CaptionWordPop captions={caps as any} fontSize={104} color="#ffffff" />
      </AbsoluteFill>

      <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', fontSize: 34, color: 'rgba(255,255,255,.85)'}}>@the.temple.trail</div>
      <div style={{position: 'absolute', top: 0, left: 0, height: 12, width: `${(f / S[8]) * 100}%`, background: GOLD}} />
    </AbsoluteFill>
  );
};
