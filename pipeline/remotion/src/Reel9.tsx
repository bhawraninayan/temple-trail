import React from 'react';
import {AbsoluteFill, Sequence, Img, Audio, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig, Easing} from 'remotion';
import {LumenCount} from '@/components/remocn/lumen-count';
import {CaptionWordPop} from '@/components/remocn/caption-word-pop';
import {Drift} from '@/components/remocn/drift';
import caps from './caps9.json';

const FONT = `@font-face{font-family:'HindiBold';src:url(${staticFile('hil.ttf')});unicode-range:U+0000-024F,U+20B9;}
@font-face{font-family:'HindiBold';src:url(${staticFile('hi.ttf')});}`;
const GOLD = '#f5c542';
const f0 = () => useCurrentFrame();
const sec = (s: number) => Math.round(s * 30);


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



const T = [0, 3.97, 7.81, 13.5, 16.13, 19.39, 24.64, 31.3, 39.4];
const S9 = T.map(sec);

// Schematic of a pinhole: upright tower -> hole -> upside-down image
const Pinhole: React.FC<{rays?: boolean}> = ({rays = true}) => {
  const f = useCurrentFrame();
  const p = !rays ? 0 : interpolate(f, [10, 60], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const q = !rays ? 0 : interpolate(f, [55, 85], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <svg width="960" height="560" viewBox="0 0 960 560">
      <rect x="0" y="0" width="960" height="560" rx="30" fill="rgba(0,0,0,0.7)" stroke={GOLD} strokeWidth="4" />
      <polygon points="150,90 90,400 210,400" fill="#e8d9b5" />
      <text x="150" y="460" fill="#fff" fontSize="40" textAnchor="middle" fontFamily="HindiBold">गोपुरम</text>
      <rect x="470" y="60" width="22" height="200" fill="#777" /><rect x="470" y="290" width="22" height="200" fill="#777" />
      <text x="481" y="530" fill={GOLD} fontSize="38" textAnchor="middle" fontFamily="HindiBold">छेद</text>
      <line x1="150" y1="90" x2={150 + (790 - 150) * p} y2={90 + (465 - 90) * p} stroke={GOLD} strokeWidth="5" />
      <line x1="150" y1="400" x2={150 + (790 - 150) * p} y2={400 + (120 - 400) * p} stroke={GOLD} strokeWidth="5" />
      <rect x="830" y="40" width="16" height="470" fill="#555" />
      <g opacity={q}><polygon points="790,465 740,120 840,120" fill="#bfae86" transform="translate(-20,0)" /></g>
      <text x="800" y="530" fill="#fff" fontSize="34" textAnchor="middle" fontFamily="HindiBold" opacity={q}>उल्टी तस्वीर</text>
    </svg>
  );
};

export const Reel9: React.FC = () => {
  const f = useCurrentFrame();
  const S = S9;
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: 'HindiBold'}}>
      <style>{FONT}</style>
      <Audio src={staticFile('r9mix.wav')} />

      {/* 0. Hook: the inverted gopuram on the wall, question on frame 1 */}
      <Sequence from={S[0]} durationInFrames={S[1] - S[0]}>
        <Photo src="v_inverted.jpg" from={[0.5, 0.5, 1.08]} to={[0.5, 0.5, 1.0]} dark={0.3} />
        <div style={{position: 'absolute', top: 230, left: 50, right: 50, textAlign: 'center', fontSize: 84, color: '#fff', lineHeight: 1.3, textShadow: '0 4px 24px #000'}}>दीवार पर पूरा मंदिर<br /><span style={{color: GOLD}}>उल्टा कैसे?</span></div>
        <Label top="विरूपाक्ष मंदिर • हम्पी" y={1180} at={sec(1.2)} />
        <div style={{position: 'absolute', right: 40, top: 560, width: 230, textAlign: 'center'}}>
          <Pop at={sec(2.4)}><Img src={staticFile('v_gopuram.jpg')} style={{width: 230, height: 300, objectFit: 'cover', objectPosition: '55% 55%', borderRadius: 16, border: `4px solid ${GOLD}`}} />
          <div style={{fontSize: 34, color: '#fff', textShadow: '0 3px 12px #000', marginTop: 6}}>असली गोपुरम</div></Pop>
        </div>
        <div style={{position: 'absolute', left: 40, top: 1640, fontSize: 30, color: 'rgba(255,255,255,.85)', textShadow: '0 2px 8px #000'}}>↑ दीवार पर उल्टी छवि (असली फोटो)</div>
      </Sequence>

      {/* 1. Not magic: a small hole (schematic) */}
      <Sequence from={S[1]} durationInFrames={S[2] - S[1]}>
        <Photo src="v_inverted.jpg" from={[0.5, 0.5, 1.2]} to={[0.5, 0.5, 1.3]} dark={0.6} />
        <Label top="जादू? नहीं" y={240} at={2} />
        <AbsoluteFill style={{alignItems: 'center', top: 470}}><Pinhole rays={false} /></AbsoluteFill>
        <div style={{position: 'absolute', top: 1060, left: 0, right: 0, textAlign: 'center', fontSize: 30, color: 'rgba(255,255,255,.8)'}}>समझाने के लिए चित्र</div>
      </Sequence>

      {/* 2. How: light through the hole -> inverted image on the opposite wall */}
      <Sequence from={S[2]} durationInFrames={S[3] - S[2]}>
        <Photo src="v_inverted.jpg" from={[0.5, 0.5, 1.05]} to={[0.5, 0.5, 1.2]} dark={0.55} />
        <AbsoluteFill style={{alignItems: 'center', top: 330}}><Pinhole /></AbsoluteFill>
        <div style={{position: 'absolute', top: 920, left: 0, right: 0, textAlign: 'center', fontSize: 30, color: 'rgba(255,255,255,.8)'}}>समझाने के लिए चित्र</div>
      </Sequence>

      {/* 3. Stone pinhole camera */}
      <Sequence from={S[3]} durationInFrames={S[4] - S[3]}>
        <Drift grow={0.05}><Photo src="v_inverted.jpg" from={[0.5, 0.5, 1.0]} to={[0.5, 0.5, 1.15]} dark={0.35} /></Drift>
        <Label top="पत्थर का पिनहोल कैमरा" y={260} at={sec(0.6)} />
      </Sequence>

      {/* 4. The number: 50 m, 9 tiers */}
      <Sequence from={S[4]} durationInFrames={S[5] - S[4]}>
        <Photo src="v_gopuram.jpg" from={[0.55, 0.55, 1.0]} to={[0.55, 0.45, 1.12]} dark={0.45} />
        <AbsoluteFill style={{top: -200}}>
          <LumenCount value={50} from={0} suffix="" eyebrow="गोपुरम की ऊँचाई" label="मीटर" countFrames={30} delay={sec(0.9)} accent={GOLD} ink="#ffffff" background="transparent" fontFamily="HindiBold" grain={false} />
        </AbsoluteFill>
        <AbsoluteFill style={{alignItems: 'center', top: 1385}}>
          <Pop at={sec(18.37 - 16.13)}><div style={{fontSize: 66, color: '#000', background: GOLD, borderRadius: 50, padding: '14px 44px'}}>9 मंज़िलें</div></Pop>
        </AbsoluteFill>
      </Sequence>

      {/* 5. Name, river, age */}
      <Sequence from={S[5]} durationInFrames={S[6] - S[5]}>
        <Photo src="v_hemakuta.jpg" from={[0.2, 0.4, 1.0]} to={[0.22, 0.35, 1.12]} dark={0.35} />
        <Label top="विरूपाक्ष मंदिर" sub="तुंगभद्रा नदी के किनारे" y={240} at={3} />
        <AbsoluteFill style={{alignItems: 'center', top: 1150}}>
          <Pop at={sec(23.04 - 19.39)}><div style={{fontSize: 60, color: '#000', background: GOLD, borderRadius: 50, padding: '14px 40px'}}>इतिहास: 7वीं सदी से</div></Pop>
        </AbsoluteFill>
      </Sequence>

      {/* 6. 1565: capital ruined, worship continues */}
      <Sequence from={S[6]} durationInFrames={S[7] - S[6]}>
        <Drift grow={0.04}><Photo src="v_hemakuta.jpg" from={[0.62, 0.7, 1.15]} to={[0.5, 0.6, 1.0]} dark={0.4} /></Drift>
        <Label top="1565: राजधानी उजड़ी" y={240} at={3} />
        <AbsoluteFill style={{alignItems: 'center', top: 1150}}>
          <Pop at={sec(28.07 - 24.64)}><div style={{fontSize: 60, color: '#000', background: GOLD, borderRadius: 50, padding: '14px 40px'}}>पूजा आज भी जारी</div></Pop>
        </AbsoluteFill>
      </Sequence>

      {/* 7. Share + CTA */}
      <Sequence from={S[7]} durationInFrames={S[8] - S[7]}>
        <Drift grow={0.05}><Photo src="v_gopuram.jpg" from={[0.5, 0.5, 1.0]} to={[0.5, 0.45, 1.12]} dark={0.55} /></Drift>
        <AbsoluteFill style={{alignItems: 'center', top: 220}}>
          <Pop at={3}><div style={{fontSize: 64, color: '#fff', textAlign: 'center', background: 'rgba(0,0,0,.55)', borderRadius: 28, padding: '22px 40px', border: `4px solid ${GOLD}`}}>उस दोस्त को भेजो<br /><span style={{color: GOLD}}>जो हम्पी जाने वाला है</span></div></Pop>
          <Pop at={sec(35.65 - 31.3)}><div style={{marginTop: 34, fontSize: 60, color: '#fff', textShadow: '0 4px 18px #000'}}>कमेंट करो: हर हर महादेव</div></Pop>
          <Pop at={sec(37.63 - 31.3)}><div style={{marginTop: 34, fontSize: 70, color: '#000', background: GOLD, borderRadius: 60, padding: '16px 50px'}}>फॉलो करो • अगला मंदिर</div></Pop>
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
