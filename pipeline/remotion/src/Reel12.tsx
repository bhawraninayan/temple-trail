import React from 'react';
import {AbsoluteFill, Sequence, Img, Audio, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig, Easing} from 'remotion';
import {LumenCount} from '@/components/remocn/lumen-count';
import {CaptionWordPop} from '@/components/remocn/caption-word-pop';
import {Drift} from '@/components/remocn/drift';
import caps from './caps12.json';

const FONT = `@font-face{font-family:'HindiBold';src:url(${staticFile('hil.ttf')});unicode-range:U+0000-024F,U+20B9;}
@font-face{font-family:'HindiBold';src:url(${staticFile('hi.ttf')});}`;
const GOLD = '#f5c542';
const sec = (s: number) => Math.round(s * 30);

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

const FitPhoto: React.FC<{src: string; z0?: number; z1?: number; top?: number; ox?: string}> = ({src, z0 = 1.0, z1 = 1.1, top = 640, ox = '50% 50%'}) => {
  const f = useCurrentFrame(); const {durationInFrames: d} = useVideoConfig();
  const z = interpolate(f, [0, d], [z0, z1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <Img src={staticFile(src)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(40px) brightness(0.45)', transform: 'scale(1.2)'}} />
      <Img src={staticFile(src)} style={{position: 'absolute', width: '100%', top, transform: `scale(${z})`, transformOrigin: ox, boxShadow: '0 20px 60px #000'}} />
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
        fontSize: 74, color: '#fff', lineHeight: 1.25}}>{top}</div>
      {sub && <div style={{marginTop: 18, fontSize: 52, color: GOLD, textShadow: '0 4px 18px #000'}}>{sub}</div>}
    </Pop>
  </AbsoluteFill>
);
const Chip: React.FC<{text: string; at: number; bg?: string; color?: string; size?: number}> = ({text, at, bg = GOLD, color = '#000', size = 62}) => (
  <Pop at={at}><div style={{display: 'inline-block', fontSize: size, color, background: bg, borderRadius: 50, padding: '14px 44px', margin: 12}}>{text}</div></Pop>
);
const Note: React.FC<{text: string; y?: number}> = ({text, y = 1660}) => (
  <div style={{position: 'absolute', left: 40, right: 40, top: y, fontSize: 30, color: 'rgba(255,255,255,.88)', textShadow: '0 2px 8px #000'}}>{text}</div>
);

// voice: first pause cut (1.4 s) then 1.15x tempo
const r = (t: number) => sec((t - (t >= 5.35 ? 1.4 : 0)) / 1.15);
const RAW = [0, 5.44, 9.413, 14.32, 19.6, 22.8, 29.2, 32.56];
const S = RAW.map(r);
export const R12_FRAMES = sec(33.5);
const seg = (i: number) => ({from: S[i], durationInFrames: (i + 1 < S.length ? S[i + 1] : R12_FRAMES) - S[i]});

export const Reel12: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: 'HindiBold'}}>
      <style>{FONT}</style>
      <Audio src={staticFile('r12mix.wav')} />

      {/* 0. Hook: real shikhara top with flag + chakra, question on frame 1 */}
      <Sequence {...seg(0)}>
        <FitPhoto src="jg_top.jpg" z0={1.0} z1={1.08} top={330} ox="50% 20%" />
        <div style={{position: 'absolute', top: 140, left: 50, right: 50, textAlign: 'center', fontSize: 86, color: '#fff', lineHeight: 1.3, background: 'rgba(0,0,0,.62)', borderRadius: 30, padding: '16px 10px', textShadow: '0 4px 24px #000'}}>65 मीटर ऊपर...<br /><span style={{color: GOLD}}>हर दिन नया झंडा?</span></div>
        <AbsoluteFill style={{top: 260}}>
          <LumenCount value={65} from={0} suffix="" label="" countFrames={14} delay={0} accent={GOLD} ink="#ffffff" background="transparent" fontFamily="HindiBold" grain={false} scale={0.55} />
        </AbsoluteFill>
        <Note text="↑ असली फोटो: जगन्नाथ मंदिर का शिखर, पुरी" />
      </Sequence>

      {/* 1. Temple, Puri */}
      <Sequence {...seg(1)}>
        <Photo src="jg_yatra.jpg" from={[0.84, 0.3, 1.0]} to={[0.84, 0.25, 1.12]} dark={0.3} />
        <Label top="जगन्नाथ मंदिर • पुरी" sub="ओडिशा" y={900} at={2} />
      </Sequence>

      {/* 2. Different flag every day on the chakra */}
      <Sequence {...seg(2)}>
        <Drift grow={0.04}><Photo src="jg_flag.jpg" from={[0.52, 0.45, 1.0]} to={[0.52, 0.35, 1.12]} dark={0.25} /></Drift>
        <AbsoluteFill style={{alignItems: 'center', top: 240, flexDirection: 'column'}}>
          <Chip text="परंपरा" at={2} bg="rgba(0,0,0,.6)" color="#fff" size={60} />
          <Chip text="हर रोज़ नया झंडा" at={r(11.64) - S[2]} size={78} />
        </AbsoluteFill>
      </Sequence>

      {/* 3. Nila Chakra: 8 metals, 3.5 m */}
      <Sequence {...seg(3)}>
        <Photo src="jg_chakra.jpg" from={[0.47, 0.6, 1.0]} to={[0.47, 0.6, 1.15]} dark={0.3} />
        <Label top="नील चक्र" y={230} at={2} />
        <AbsoluteFill style={{alignItems: 'center', top: 420, flexDirection: 'column'}}>
          <Chip text="8 धातुओं से बना" at={r(16.0) - S[3]} size={66} />
          <Chip text="3.5 मीटर ऊँचा" at={r(17.6) - S[3]} size={66} />
        </AbsoluteFill>
      </Sequence>

      {/* 4. Whisper: the real surprise is the deities */}
      <Sequence {...seg(4)}>
        <AbsoluteFill style={{filter: 'brightness(0.7)'}}><Photo src="jg_night.jpg" from={[0.53, 0.8, 1.15]} to={[0.53, 0.8, 1.0]} dark={0.35} /></AbsoluteFill>
        <Label top="असली हैरानी..." sub="मूर्तियों में" y={300} at={r(21.2) - S[4] - 10} />
      </Sequence>

      {/* 5. Wooden deity, replaced every 12 or 19 years */}
      <Sequence {...seg(5)}>
        <Photo src="jg_rath15.jpg" from={[0.6, 0.55, 1.0]} to={[0.6, 0.6, 1.25]} dark={0.3} />
        <AbsoluteFill style={{alignItems: 'center', top: 230, flexDirection: 'column'}}>
          <Chip text="नीम की लकड़ी" at={r(24.48) - S[5]} size={72} />
          <Chip text="हर 12 या 19 साल में नई" at={r(26.32) - S[5]} bg="#d83a2e" color="#fff" size={62} />
        </AbsoluteFill>
        <Note text="↑ रथ यात्रा 2015: नबकलेबर के बाद नई मूर्तियों वाला जगन्नाथ का रथ" y={1640} />
      </Sequence>

      {/* 6. Nabakalebara */}
      <Sequence {...seg(6)}>
        <Photo src="jg_rath15.jpg" from={[0.6, 0.6, 1.25]} to={[0.6, 0.5, 1.05]} dark={0.35} />
        <Label top="नबकलेबर" sub="मूर्ति बदलने की रस्म" y={260} at={r(31.04) - S[6]} />
      </Sequence>

      {/* 7. Share + CTA */}
      <Sequence {...seg(7)}>
        <Drift grow={0.05}><Photo src="jg_yatra.jpg" from={[0.35, 0.5, 1.05]} to={[0.35, 0.45, 1.15]} dark={0.55} /></Drift>
        <AbsoluteFill style={{alignItems: 'center', top: 220}}>
          <Pop at={3}><div style={{fontSize: 62, color: '#fff', textAlign: 'center', background: 'rgba(0,0,0,.55)', borderRadius: 28, padding: '22px 40px', border: `4px solid ${GOLD}`}}>उस दोस्त को भेजो<br /><span style={{color: GOLD}}>जो पुरी जाने वाला है</span></div></Pop>
          <Pop at={r(35.41) - S[7]}><div style={{marginTop: 34, fontSize: 60, color: '#fff', textShadow: '0 4px 18px #000'}}>कमेंट करो: जय जगन्नाथ</div></Pop>
          <Pop at={r(37.52) - S[7]}><div style={{marginTop: 34, fontSize: 70, color: '#000', background: GOLD, borderRadius: 60, padding: '16px 50px'}}>फॉलो करो • अगला मंदिर</div></Pop>
        </AbsoluteFill>
        <Note text="↑ रथ यात्रा, पुरी" y={1640} />
      </Sequence>

      <div style={{position: 'absolute', bottom: 36, left: 0, right: 0, textAlign: 'center', fontSize: 24, color: 'rgba(255,255,255,.7)'}}>Photos: Wikimedia Commons (CC BY-SA)</div>

      <AbsoluteFill style={{justifyContent: 'flex-end', paddingBottom: 300}}>
        <CaptionWordPop captions={caps as any} fontSize={104} color="#ffffff" />
      </AbsoluteFill>

      <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', fontSize: 34, color: 'rgba(255,255,255,.85)'}}>@the.temple.trail</div>
      <div style={{position: 'absolute', top: 0, left: 0, height: 12, width: `${(f / R12_FRAMES) * 100}%`, background: GOLD}} />
    </AbsoluteFill>
  );
};
