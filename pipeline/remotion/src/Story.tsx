import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
const FONT = `@font-face{font-family:'HindiBold';src:url(${staticFile('hil.ttf')});unicode-range:U+0000-024F;}
@font-face{font-family:'HindiBold';src:url(${staticFile('hi.ttf')});}`;
const GOLD = '#f5c542';
export const Story: React.FC = () => (
  <AbsoluteFill style={{background: '#000', fontFamily: 'HindiBold'}}>
    <style>{FONT}</style>
    <Img src={staticFile('vit.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(40px) brightness(0.45)', transform: 'scale(1.2)'}} />
    <Img src={staticFile('vit.jpg')} style={{position: 'absolute', height: 1150, left: -470, top: 520}} />
    <div style={{position: 'absolute', top: 200, width: '100%', textAlign: 'center', color: '#fff', fontSize: 64}}>अगला मंदिर, कल</div>
    <div style={{position: 'absolute', top: 300, width: '100%', textAlign: 'center', color: GOLD, fontSize: 96}}>विट्ठल मंदिर, हम्पी</div>
    <div style={{position: 'absolute', top: 1700, width: '100%', textAlign: 'center', color: '#fff', fontSize: 62, textShadow: '0 4px 18px #000'}}>पत्थर का ये रथ… देखा है? 👀</div>
    <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', fontSize: 36, color: 'rgba(255,255,255,.85)'}}>@the.temple.trail</div>
    <div style={{position: 'absolute', bottom: 40, width: '100%', textAlign: 'center', fontSize: 26, color: 'rgba(255,255,255,.7)'}}>Photo: Arian Zwegers, CC BY 2.0, via Wikimedia Commons</div>
  </AbsoluteFill>
);
