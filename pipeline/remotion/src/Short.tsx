import React from 'react';
import {AbsoluteFill, Sequence, Img, Audio, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig, Easing} from 'remotion';
import {LumenCount} from '@/components/remocn/lumen-count';
import {CaptionWordPop} from '@/components/remocn/caption-word-pop';

const FONT = `@font-face{font-family:'HindiBold';src:url(${staticFile('hil.ttf')});unicode-range:U+0000-024F,U+20B9;}
@font-face{font-family:'HindiBold';src:url(${staticFile('hi.ttf')});}`;
const GOLD = '#f5c542';
type V3 = [number, number, number];
export type Scene = {from: number; dur: number; kind?: 'photo' | 'fit' | 'door' | 'flame'; src?: string; a?: V3; b?: V3; top?: number; dark?: number; gray?: boolean; tilt?: number;
  hook?: [string, string]; label?: string; sub?: string; at?: number; chips?: {t: string; at: number; bg?: string; color?: string; size?: number}[];
  count?: {v: number; prefix?: string; suffix?: string; label: string; at: number; scale?: number}; note?: string; cta?: [string, string, number]};
export type Short = {id: string; audio: string; dur: number; caps: any[]; scenes: Scene[]};

// Full-frame photo. a/b = [focusX, focusY, zoom] at start / end.
const Photo: React.FC<Scene> = ({src, a = [0.5, 0.5, 1.02], b = [0.5, 0.5, 1.14], dark = 0.35, gray}) => {
  const f = useCurrentFrame(); const {durationInFrames: d} = useVideoConfig();
  const p = interpolate(f, [0, d], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)});
  const [x, y, z] = [0, 1, 2].map((i) => a[i] + (b[i] - a[i]) * p);
  return <AbsoluteFill style={{overflow: 'hidden', background: '#000', filter: gray ? 'grayscale(1) sepia(.35) brightness(.75)' : undefined}}>
    <Img src={staticFile(src!)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${x * 100}% ${y * 100}%`, transformOrigin: `${x * 100}% ${y * 100}%`, transform: `scale(${z})`}} />
  </AbsoluteFill>;
};
// Whole landscape photo, uncropped, over a blurred copy.
const Fit: React.FC<Scene> = ({src, a = [0, 0, 1], b = [0, 0, 1.08], top = 560}) => {
  const f = useCurrentFrame(); const {durationInFrames: d} = useVideoConfig();
  const z = interpolate(f, [0, d], [a[2], b[2]], {extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
    <Img src={staticFile(src!)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(40px) brightness(0.45)', transform: 'scale(1.2)'}} />
    <Img src={staticFile(src!)} style={{position: 'absolute', width: '100%', top, transform: `scale(${z})`, boxShadow: '0 20px 60px #000'}} />
  </AbsoluteFill>;
};
// Labelled drawing of a sealed vault door with a serpent.
const Door: React.FC = () => {
  const f = useCurrentFrame(); const glow = 0.55 + 0.45 * Math.sin(f / 9); const z = 1 + f / 1400;
  const len = 1500, dr = interpolate(f, [4, 50], [len, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 48%, #4a3216 0%, #1a0f06 55%, #050302 100%)'}}>
    <svg viewBox="0 0 1080 1920" style={{transform: `scale(${z})`}}>
      <path d="M210 1420 V760 Q540 420 870 760 V1420 Z" fill="#2b1c10" stroke="#8a6428" strokeWidth={26} />
      <line x1={540} y1={600} x2={540} y2={1420} stroke="#120a05" strokeWidth={10} />
      {[...Array(24)].map((_, i) => <circle key={i} cx={270 + (i % 4) * 180} cy={800 + Math.floor(i / 4) * 112} r={11} fill="#9b7434" />)}
      <path d="M440 1320 C700 1330 730 1200 540 1170 C350 1140 360 1010 540 990 C690 970 690 880 560 850" fill="none" stroke={GOLD} strokeWidth={46} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={dr} />
      <g opacity={interpolate(f, [44, 54], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}>
        <path d="M560 880 C450 850 440 720 540 690 C640 720 660 840 560 880 Z" fill={GOLD} stroke="#6b4a12" strokeWidth={6} />
        <circle cx={515} cy={765} r={13} fill="#c21807" opacity={glow} /><circle cx={575} cy={765} r={13} fill="#c21807" opacity={glow} />
      </g>
    </svg>
  </AbsoluteFill>;
};
// Labelled drawing: natural flames coming out of a rock cleft.
const Flame: React.FC = () => {
  const f = useCurrentFrame();
  const fl = (x: number, y: number, s: number, ph: number) => { const w = Math.sin(f / 4 + ph) * 14, h = 1 + 0.12 * Math.sin(f / 3 + ph * 2);
    return <g key={ph} transform={`translate(${x} ${y}) scale(${s} ${s * h})`}>
      <path d={`M0 0 C-90 -20 -80 -140 ${-20 + w} -190 C${-10 + w} -230 ${w} -260 ${10 + w} -330 C${50 + w} -240 95 -150 70 -60 C55 -10 30 0 0 0 Z`} fill="#ff7a18" />
      <path d={`M5 -4 C-50 -20 -40 -100 ${w * .7} -150 C${10 + w * .7} -170 ${12 + w} -190 ${14 + w} -220 C40 -150 60 -90 42 -40 C32 -8 20 -2 5 -4 Z`} fill="#ffd34d" />
    </g>; };
  return <AbsoluteFill style={{background: `radial-gradient(circle at 50% 58%, rgba(190,84,18,${0.75 + 0.1 * Math.sin(f / 5)}) 0%, #2a1208 45%, #080302 100%)`}}>
    <svg viewBox="0 0 1080 1920">
      <path d="M0 1920 V1180 L160 1090 L300 1150 L430 1120 L520 1190 L600 1130 L760 1160 L900 1070 L1080 1150 V1920 Z" fill="#1d130d" />
      <path d="M0 0 H1080 V560 L930 640 L800 560 L640 610 L480 540 L330 620 L150 550 L0 650 Z" fill="#150d08" />
      {fl(520, 1205, 1.25, 0)}{fl(290, 1160, .7, 2)}{fl(770, 1170, .8, 4)}
    </svg>
  </AbsoluteFill>;
};
const Pop: React.FC<{children: React.ReactNode; at?: number; style?: React.CSSProperties}> = ({children, at = 0, style}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const s = spring({frame: f - at, fps, config: {damping: 11, stiffness: 160}});
  return <div style={{transform: `scale(${0.4 + 0.6 * s})`, opacity: Math.min(1, s * 1.5), ...style}}>{children}</div>;
};
const SceneView: React.FC<Scene> = (s) => {
  const f = useCurrentFrame(); const dark = s.dark ?? 0.35;
  return <AbsoluteFill>
    <AbsoluteFill style={{transform: s.tilt ? `scale(1.24) rotate(${interpolate(f, [s.at ?? 0, (s.at ?? 0) + 24], [0, s.tilt], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)})}deg)` : undefined}}>
      {s.kind === 'door' ? <Door /> : s.kind === 'flame' ? <Flame /> : s.kind === 'fit' ? <Fit {...s} /> : <Photo {...s} />}
    </AbsoluteFill>
    <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(0,0,0,${dark + 0.2}) 0%, rgba(0,0,0,${dark * 0.4}) 38%, rgba(0,0,0,${dark * 0.4}) 60%, rgba(0,0,0,${dark + 0.3}) 100%)`}} />
    {s.hook && <div style={{position: 'absolute', top: 200, left: 40, right: 40, textAlign: 'center', fontSize: 96, color: '#fff', lineHeight: 1.3, textShadow: '0 4px 24px #000, 0 0 10px #000'}}>{s.hook[0]}<br /><span style={{color: GOLD}}>{s.hook[1]}</span></div>}
    {(s.label || s.chips) && <AbsoluteFill style={{alignItems: 'center', top: 210, padding: '0 40px', textAlign: 'center'}}>
      {s.label && <Pop at={2}><div style={{display: 'inline-block', background: 'rgba(0,0,0,0.6)', border: `4px solid ${GOLD}`, borderRadius: 26, padding: '16px 38px', fontSize: 74, color: '#fff', lineHeight: 1.25}}>{s.label}</div>
        {s.sub && <div style={{marginTop: 14, fontSize: 50, color: GOLD, textShadow: '0 4px 18px #000, 0 0 8px #000'}}>{s.sub}</div>}</Pop>}
      {s.chips?.map((c, i) => <Pop key={i} at={c.at}><div style={{display: 'inline-block', fontSize: c.size ?? 64, lineHeight: 1.25, color: c.color ?? '#000', background: c.bg ?? GOLD, borderRadius: 44, padding: '14px 40px', marginTop: 22}}>{c.t}</div></Pop>)}
    </AbsoluteFill>}
    {s.count && <Sequence from={s.count.at}><AbsoluteFill style={{top: -40}}><LumenCount value={s.count.v} from={0} suffix={s.count.suffix} label={s.count.label} scale={s.count.scale ?? 0.9} countFrames={24} delay={0} accent={GOLD} ink="#ffffff" background="transparent" fontFamily="HindiBold" grain={false} /></AbsoluteFill></Sequence>}
    {s.cta && <AbsoluteFill style={{alignItems: 'center', top: 210}}>
      <Pop at={3}><div style={{fontSize: 62, color: '#fff', textAlign: 'center', lineHeight: 1.35, background: 'rgba(0,0,0,.6)', borderRadius: 28, padding: '22px 40px', border: `4px solid ${GOLD}`}}>{s.cta[0]}<br /><span style={{color: GOLD}}>{s.cta[1]}</span></div></Pop>
      <Pop at={s.cta[2]}><div style={{marginTop: 34, fontSize: 66, color: '#000', background: GOLD, borderRadius: 60, padding: '16px 50px'}}>फॉलो करो • अगला मंदिर</div></Pop>
    </AbsoluteFill>}
    {s.note && <div style={{position: 'absolute', left: 40, right: 40, top: 1660, fontSize: 32, textAlign: 'center', color: 'rgba(255,255,255,.92)', textShadow: '0 2px 8px #000, 0 0 6px #000'}}>{s.note}</div>}
  </AbsoluteFill>;
};
export const ShortReel: React.FC<Short> = ({audio, dur, caps, scenes}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: '#000', fontFamily: 'HindiBold'}}>
    <style>{FONT}</style>
    <Audio src={staticFile(audio)} />
    {scenes.map((s, i) => <Sequence key={i} from={s.from} durationInFrames={s.dur}><SceneView {...s} /></Sequence>)}
    <AbsoluteFill style={{justifyContent: 'flex-end', paddingBottom: 330}}><CaptionWordPop captions={caps as any} fontSize={100} color="#ffffff" /></AbsoluteFill>
    <div style={{position: 'absolute', bottom: 36, left: 0, right: 0, textAlign: 'center', fontSize: 24, color: 'rgba(255,255,255,.75)'}}>Photos: Wikimedia Commons • credits in caption</div>
    <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', fontSize: 34, color: 'rgba(255,255,255,.85)', textShadow: '0 2px 8px #000'}}>@the.temple.trail</div>
    <div style={{position: 'absolute', top: 0, left: 0, height: 12, width: `${(f / dur) * 100}%`, background: GOLD}} />
  </AbsoluteFill>;
};
