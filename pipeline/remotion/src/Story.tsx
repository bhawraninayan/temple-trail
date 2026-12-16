import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
const FONT = `@font-face{font-family:'HindiBold';src:url(${staticFile('hil.ttf')});unicode-range:U+0000-024F;}
@font-face{font-family:'HindiBold';src:url(${staticFile('hi.ttf')});}`;
const GOLD = '#f5c542';
export const Story: React.FC = () => (
  <AbsoluteFill style={{background: '#000', fontFamily: 'HindiBold'}}>
    <style>{FONT}</style>
    <Img src={staticFile('kj.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover'}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.75) 0%, rgba(0,0,0,.1) 35%, rgba(0,0,0,.1) 70%, rgba(0,0,0,.8) 100%)'}} />
    <div style={{position: 'absolute', top: 200, width: '100%', textAlign: 'center', color: '#fff', fontSize: 64}}>अगला मंदिर, कल</div>
    <div style={{position: 'absolute', top: 300, width: '100%', textAlign: 'center', color: GOLD, fontSize: 96}}>खजुराहो</div>
    <div style={{position: 'absolute', top: 430, width: '100%', textAlign: 'center', color: '#fff', fontSize: 48}}>कंदारिया महादेव मंदिर</div>
    <div style={{position: 'absolute', top: 1660, left: 40, right: 40, textAlign: 'center', color: '#fff', fontSize: 62, textShadow: '0 4px 18px #000'}}>पत्थर पर इतनी बारीक नक्काशी… कैसे?</div>
    <div style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', fontSize: 36, color: 'rgba(255,255,255,.85)'}}>@the.temple.trail</div>
    <div style={{position: 'absolute', bottom: 40, width: '100%', textAlign: 'center', fontSize: 26, color: 'rgba(255,255,255,.7)'}}>Photo: Rohit Sharma, CC BY-SA 4.0, via Wikimedia Commons</div>
  </AbsoluteFill>
);
