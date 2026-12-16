import React from 'react';
import {AbsoluteFill, Sequence, Img, Audio, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig, Easing} from 'remotion';
import {LumenCount} from '@/components/remocn/lumen-count';
import {CaptionWordPop} from '@/components/remocn/caption-word-pop';
import {Drift} from '@/components/remocn/drift';
import caps from './caps11.json';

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






const FitPhoto: React.FC<{src: string; z0?: number; z1?: number; top?: number}> = ({src, z0 = 1.0, z1 = 1.1, top = 640}) => {
  const f = useCurrentFrame(); const {durationInFrames: d} = useVideoConfig();
  const z = interpolate(f, [0, d], [z0, z1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <Img src={staticFile(src)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(40px) brightness(0.45)', transform: 'scale(1.2)'}} />
      <Img src={staticFile(src)} style={{position: 'absolute', width: '100%', top, transform: `scale(${z})`, transformOrigin: '50% 50%', boxShadow: '0 20px 60px #000'}} />
    </AbsoluteFill>
  );
};

const r = (t: number) => sec((t - (t >= 4.65 ? 1.2 : 0)) / 1.2);
const RAW = [0, 4.65, 7.12, 10.56, 15.67, 19.44, 23.92, 25.52, 30.08, 36.48];
const S = RAW.map(r);
export const R11_FRAMES = sec(36.34);

const Chip: React.FC<{text: string; at: number; bg?: string; color?: string; size?: number}> = ({text, at, bg = GOLD, color = '#000', size = 62}) => (
  <Pop at={at}><div style={{display: 'inline-block', fontSize: size, color, background: bg, borderRadius: 50, padding: '14px 44px', margin: 12}}>{text}</div></Pop>
);
const Note: React.FC<{text: string}> = ({text}) => (
  <div style={{position: 'absolute', left: 40, top: 1640, fontSize: 30, color: 'rgba(255,255,255,.85)', textShadow: '0 2px 8px #000'}}>{text}</div>
);
const seg = (i: number) => ({from: S[i], durationInFrames: (i + 1 < S.length ? S[i + 1] : R11_FRAMES) - S[i]});

export const Reel11: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#000', fontFamily: 'HindiBold'}}>
      <style>{FONT}</style>
      <Audio src={staticFile('r11mix.wav')} />

      {/* 0. Hook: south gopuram, question on frame 1 */}
      <Sequence {...seg(0)}>
        <Photo src="mk_south.jpg" from={[0.62, 0.6, 1.15]} to={[0.62, 0.45, 1.0]} dark={0.3} />
        <div style={{position: 'absolute', top: 220, left: 50, right: 50, textAlign: 'center', fontSize: 92, color: '#fff', lineHeight: 1.3, textShadow: '0 4px 24px #000'}}>एक ही मीनार पर<br /><span style={{color: GOLD}}>1500+ मूर्तियाँ?</span></div>
        <Note text="↑ असली फोटो: मीनाक्षी मंदिर, मदुरै" />
      </Sequence>

      {/* 1. Meenakshi temple, Madurai */}
      <Sequence {...seg(1)}>
        <Photo src="mk_aerial.jpg" from={[0.8, 0.5, 1.0]} to={[0.78, 0.5, 1.1]} dark={0.3} />
        <Label top="मीनाक्षी मंदिर • मदुरै" y={230} at={2} />
      </Sequence>

      {/* 2. South tower 52 m */}
      <Sequence {...seg(2)}>
        <FitPhoto src="mk_south.jpg" z0={1.25} z1={1.35} top={620} />
        <Label top="दक्षिणी गोपुरम" y={230} at={2} />
        <AbsoluteFill style={{alignItems: 'center', top: 470}}>
          <Chip text="52 मीटर ऊँचा" at={r(8.48) - S[2]} size={84} />
        </AbsoluteFill>
      </Sequence>

      {/* 3. 1500+ characters on this one tower */}
      <Sequence {...seg(3)}>
        <Drift grow={0.05}><Photo src="mk_south.jpg" from={[0.55, 0.75, 1.6]} to={[0.75, 0.7, 1.8]} dark={0.4} /></Drift>
        <AbsoluteFill style={{top: -60}}>
          <LumenCount value={1500} from={0} suffix="+" label="पौराणिक किरदार" countFrames={30} delay={r(12.35) - S[3]} accent={GOLD} ink="#ffffff" background="transparent" fontFamily="HindiBold" grain={false} />
        </AbsoluteFill>
        <Label top="सिर्फ इस एक मीनार पर" y={230} at={2} />
      </Sequence>

      {/* 4. 14 gopurams */}
      <Sequence {...seg(4)}>
        <FitPhoto src="mk_city.jpg" z0={1.05} z1={1.15} top={600} />
        <AbsoluteFill style={{alignItems: 'center', top: 260, flexDirection: 'column'}}>
          <Chip text="एक नहीं..." at={r(17.04) - S[4]} bg="rgba(0,0,0,.6)" color="#fff" size={76} />
          <Chip text="पूरे 14 गोपुरम" at={r(18.24) - S[4]} size={86} />
        </AbsoluteFill>
        <Note text="↑ मदुरै शहर से दिखते मंदिर के गोपुरम" />
      </Sequence>

      {/* 5. Destroyed in the 14th century */}
      <Sequence {...seg(5)}>
        <AbsoluteFill style={{filter: 'grayscale(1) brightness(0.6)'}}><Photo src="mk_gopuram.jpg" from={[0.5, 0.5, 1.15]} to={[0.5, 0.5, 1.0]} dark={0.4} /></AbsoluteFill>
        <AbsoluteFill style={{alignItems: 'center', top: 260, flexDirection: 'column'}}>
          <Chip text="14वीं सदी" at={2} size={80} />
          <Chip text="दिल्ली सल्तनत की सेना ने तोड़ा" at={r(22.68) - S[5]} bg="#d83a2e" color="#fff" size={58} />
        </AbsoluteFill>
      </Sequence>

      {/* 6. Rebuilt */}
      <Sequence {...seg(6)}>
        <Photo src="mk_gopuram.jpg" from={[0.5, 0.5, 1.0]} to={[0.5, 0.45, 1.08]} dark={0.3} />
        <Label top="फिर से खड़ा हुआ" y={250} at={2} />
      </Sequence>

      {/* 7. Thousand pillar hall, Nayak period */}
      <Sequence {...seg(7)}>
        <Photo src="mk_hall.jpg" from={[0.4, 0.5, 1.0]} to={[0.6, 0.5, 1.1]} dark={0.35} />
        <Label top="हज़ार खंभों वाला मंडप" sub="नायक राजाओं के समय" y={230} at={r(27.52) - S[7]} />
      </Sequence>

      {/* 8. Deities */}
      <Sequence {...seg(8)}>
        <Photo src="mk_kulam.jpg" from={[0.5, 0.6, 1.0]} to={[0.52, 0.6, 1.1]} dark={0.4} />
        <AbsoluteFill style={{alignItems: 'center', top: 260, flexDirection: 'column'}}>
          <Chip text="देवी मीनाक्षी = पार्वती" at={r(31.24) - S[8]} size={66} />
          <Chip text="सुंदरेश्वर = शिव" at={r(33.8) - S[8]} size={66} />
        </AbsoluteFill>
        <Note text="↑ स्वर्ण कमल तालाब, मंदिर के अंदर" />
      </Sequence>

      {/* 9. Share + CTA */}
      <Sequence {...seg(9)}>
        <Drift grow={0.05}><Photo src="mk_aerial.jpg" from={[0.6, 0.5, 1.05]} to={[0.6, 0.45, 1.15]} dark={0.55} /></Drift>
        <AbsoluteFill style={{alignItems: 'center', top: 220}}>
          <Pop at={3}><div style={{fontSize: 62, color: '#fff', textAlign: 'center', background: 'rgba(0,0,0,.55)', borderRadius: 28, padding: '22px 40px', border: `4px solid ${GOLD}`}}>उस दोस्त को भेजो<br /><span style={{color: GOLD}}>जो कहता है सारे मंदिर देख लिए</span></div></Pop>
          <Pop at={r(40.88) - S[9]}><div style={{marginTop: 34, fontSize: 60, color: '#fff', textShadow: '0 4px 18px #000'}}>कमेंट करो: मीनाक्षी अम्मन</div></Pop>
          <Pop at={r(42.8) - S[9]}><div style={{marginTop: 34, fontSize: 70, color: '#000', background: GOLD, borderRadius: 60, padding: '16px 50px'}}>फॉलो करो • अगला मंदिर</div></Pop>
        </AbsoluteFill>
      </Sequence>

      <div style={{position: 'absolute', bottom: 36, left: 0, right: 0, textAlign: 'center', fontSize: 24, color: 'rgba(255,255,255,.7)'}}>Photos: Wikimedia Commons (CC BY / CC BY-SA)</div>

      <AbsoluteFill style={{justifyContent: 'flex-end', paddingBottom: 300}}>
        <CaptionWordPop captions={caps as any} fontSize={104} color="#ffffff" />
      </AbsoluteFill>

      <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', fontSize: 34, color: 'rgba(255,255,255,.85)'}}>@the.temple.trail</div>
      <div style={{position: 'absolute', top: 0, left: 0, height: 12, width: `${(f / R11_FRAMES) * 100}%`, background: GOLD}} />
    </AbsoluteFill>
  );
};
