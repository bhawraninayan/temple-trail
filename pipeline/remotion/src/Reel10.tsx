import React from 'react';
import {AbsoluteFill, Sequence, Img, Audio, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig, Easing} from 'remotion';
import {LumenCount} from '@/components/remocn/lumen-count';
import {CaptionWordPop} from '@/components/remocn/caption-word-pop';
import {Drift} from '@/components/remocn/drift';
import caps from './caps10.json';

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




const K = 1.14;
const r = (raw: number) => sec(raw / K);
const RAW = [0, 3.6, 10.09, 14.97, 18.49, 26.17, 31.9, 40.35];
const S10 = RAW.map(r);
export const R10_FRAMES = S10[7];

const Chip: React.FC<{text: string; at: number; bg?: string; color?: string; size?: number}> = ({text, at, bg = GOLD, color = '#000', size = 62}) => (
  <Pop at={at}><div style={{display: 'inline-block', fontSize: size, color, background: bg, borderRadius: 50, padding: '14px 44px', margin: 12}}>{text}</div></Pop>
);

export const Reel10: React.FC = () => {
  const f = useCurrentFrame();
  const S = S10;
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: 'HindiBold'}}>
      <style>{FONT}</style>
      <Audio src={staticFile('r10mix.wav')} />

      {/* 0. Hook: real musical pillars, question on frame 1 */}
      <Sequence from={S[0]} durationInFrames={S[1] - S[0]}>
        <Photo src="vt_pillars.jpg" from={[0.62, 0.5, 1.1]} to={[0.6, 0.5, 1.0]} dark={0.3} />
        <div style={{position: 'absolute', top: 220, left: 50, right: 50, textAlign: 'center', fontSize: 92, color: '#fff', lineHeight: 1.3, textShadow: '0 4px 24px #000'}}>पत्थर के खंभे<br /><span style={{color: GOLD}}>जो संगीत बजाते हैं?</span></div>
        <div style={{position: 'absolute', left: 40, top: 1660, fontSize: 30, color: 'rgba(255,255,255,.85)', textShadow: '0 2px 8px #000'}}>↑ असली फोटो: विट्ठल मंदिर, हम्पी</div>
      </Sequence>

      {/* 1. Vittala temple, 56 pillars */}
      <Sequence from={S[1]} durationInFrames={S[2] - S[1]}>
        <Photo src="vt_hall.jpg" from={[0.5, 0.5, 1.0]} to={[0.5, 0.45, 1.12]} dark={0.45} />
        <Label top="विजय विट्ठल मंदिर • हम्पी" y={230} at={2} />
        <AbsoluteFill style={{top: -40}}>
          <LumenCount value={56} from={0} suffix="" label="संगीत वाले खंभे" countFrames={24} delay={r(6.44) - S[1]} accent={GOLD} ink="#ffffff" background="transparent" fontFamily="HindiBold" grain={false} />
        </AbsoluteFill>
      </Sequence>

      {/* 2. Bell, mridang, veena */}
      <Sequence from={S[2]} durationInFrames={S[3] - S[2]}>
        <Photo src="vt_pillars.jpg" from={[0.25, 0.5, 1.0]} to={[0.7, 0.5, 1.05]} dark={0.4} />
        <AbsoluteFill style={{alignItems: 'center', top: 300, flexDirection: 'column'}}>
          <Chip text="🔔 घंटी" at={r(10.96) - S[2]} size={76} />
          <Chip text="🥁 मृदंग" at={r(12.32) - S[2]} size={76} />
          <Chip text="🎶 वीणा" at={r(13.88) - S[2]} size={76} />
        </AbsoluteFill>
      </Sequence>

      {/* 3. Not hollow: solid granite */}
      <Sequence from={S[3]} durationInFrames={S[4] - S[3]}>
        <Drift grow={0.05}><Photo src="vt_pillars.jpg" from={[0.6, 0.45, 1.25]} to={[0.6, 0.45, 1.45]} dark={0.35} /></Drift>
        <Label top="खोखले नहीं" y={250} at={2} />
        <AbsoluteFill style={{alignItems: 'center', top: 470}}>
          <Chip text="ठोस ग्रेनाइट पत्थर" at={r(16.72) - S[3]} size={70} />
        </AbsoluteFill>
      </Sequence>

      {/* 4. SaReGaMa pillars, now tapping is banned */}
      <Sequence from={S[4]} durationInFrames={S[5] - S[4]}>
        <Photo src="vt_hall.jpg" from={[0.62, 0.55, 1.25]} to={[0.45, 0.55, 1.1]} dark={0.45} />
        <Label top="सा रे गा मा खंभे" y={240} at={r(19.32) - S[4]} />
        <AbsoluteFill style={{alignItems: 'center', top: 1120, flexDirection: 'column'}}>
          <Chip text="🚫 अब बजाना मना" at={r(21.32) - S[4]} bg="#d83a2e" color="#fff" size={70} />
          <Pop at={r(23.92) - S[4]}><div style={{marginTop: 10, fontSize: 52, color: '#fff', textShadow: '0 4px 18px #000'}}>सालों की थपकियों से नुकसान</div></Pop>
        </AbsoluteFill>
      </Sequence>

      {/* 5. Stone chariot = Garuda shrine */}
      <Sequence from={S[5]} durationInFrames={r(28.88) - S[5]}>
        <Photo src="vt_chariot2.jpg" from={[0.42, 0.5, 1.0]} to={[0.42, 0.5, 1.1]} dark={0.35} />
        <Label top="इसी आँगन में" y={250} at={2} />
      </Sequence>
      <Sequence from={r(28.88)} durationInFrames={S[6] - r(28.88)}>
        <Photo src="vt_chariot.jpg" from={[0.5, 0.35, 1.0]} to={[0.5, 0.3, 1.1]} dark={0.35} />
        <Label top="पत्थर का रथ" y={230} at={2} />
        <AbsoluteFill style={{alignItems: 'center', top: 1130}}>
          <Chip text="= गरुड़ का मंदिर" at={r(30.4) - r(28.88)} size={70} />
        </AbsoluteFill>
      </Sequence>

      {/* 6. Share + CTA */}
      <Sequence from={S[6]} durationInFrames={S[7] - S[6]}>
        <Drift grow={0.05}><Photo src="vt_gopuram.jpg" from={[0.5, 0.4, 1.0]} to={[0.5, 0.35, 1.1]} dark={0.55} /></Drift>
        <AbsoluteFill style={{alignItems: 'center', top: 220}}>
          <Pop at={3}><div style={{fontSize: 64, color: '#fff', textAlign: 'center', background: 'rgba(0,0,0,.55)', borderRadius: 28, padding: '22px 40px', border: `4px solid ${GOLD}`}}>उस दोस्त को भेजो<br /><span style={{color: GOLD}}>जो कहता है पत्थर बोलते नहीं</span></div></Pop>
          <Pop at={r(36.04) - S[6]}><div style={{marginTop: 34, fontSize: 60, color: '#fff', textShadow: '0 4px 18px #000'}}>कमेंट करो: जय श्री कृष्ण</div></Pop>
          <Pop at={r(37.94) - S[6]}><div style={{marginTop: 34, fontSize: 70, color: '#000', background: GOLD, borderRadius: 60, padding: '16px 50px'}}>फॉलो करो • अगला मंदिर</div></Pop>
        </AbsoluteFill>
      </Sequence>

      <div style={{position: 'absolute', bottom: 36, left: 0, right: 0, textAlign: 'center', fontSize: 24, color: 'rgba(255,255,255,.7)'}}>Photos: Wikimedia Commons (CC BY / CC BY-SA)</div>

      <AbsoluteFill style={{justifyContent: 'flex-end', paddingBottom: 300}}>
        <CaptionWordPop captions={caps as any} fontSize={104} color="#ffffff" />
      </AbsoluteFill>

      <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', fontSize: 34, color: 'rgba(255,255,255,.85)'}}>@the.temple.trail</div>
      <div style={{position: 'absolute', top: 0, left: 0, height: 12, width: `${(f / S[7]) * 100}%`, background: GOLD}} />
    </AbsoluteFill>
  );
};
