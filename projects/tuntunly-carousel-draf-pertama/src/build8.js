const fs=require('fs');
const I=require('../../../claude/vibedesign/engine/core/ilustrasi.js');
const {telur,tabung,adegan}=I;
const OFF='#F6F1E7',OR='#FF5A1F',PAPER='#E8E3DA',CHAR='#17161C',COB='#2747FF';
const P=(d,fill,extra='')=>`<path d="${d}" fill="${fill}"${extra}/>`;
const S=(d,c,w,extra='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
function lembar(x,y,w,h){const k=Math.min(w,h)*0.3;
 const body=`M${x+18} ${y+6} C${x+w*0.3} ${y} ${x+w*0.5} ${y-2} ${x+w-k} ${y-2} C${x+w-k*0.6} ${y+k*0.4} ${x+w-k*0.3} ${y+k*0.7} ${x+w+2} ${y+k} C${x+w+6} ${y+h*0.45} ${x+w+10} ${y+h*0.8} ${x+w+6} ${y+h} L${x-4} ${y+h} C${x-8} ${y+h*0.7} ${x-6} ${y+h*0.35} ${x} ${y+24} C${x} ${y+12} ${x+6} ${y+7} ${x+18} ${y+6} Z`;
 const edge=`M${x+w-k} ${y-2} C${x+w-k*0.82} ${y+k*0.55} ${x+w-k*0.4} ${y+k*0.92} ${x+w+2} ${y+k}`;
 const flap=edge+` C${x+w-k*0.3} ${y+k*0.7} ${x+w-k*0.6} ${y+k*0.4} ${x+w-k} ${y-2} Z`;
 return {body,flap,edge};}
const rr=(x,y,w,h,r)=>`M${x+r} ${y} H${x+w-r} Q${x+w} ${y} ${x+w} ${y+r} V${y+h-r} Q${x+w} ${y+h} ${x+w-r} ${y+h} H${x+r} Q${x} ${y+h} ${x} ${y+h-r} V${y+r} Q${x} ${y} ${x+r} ${y} Z`;

// Scene: camera in front of the mascot; laptop lid (back) in the foreground; the SCREEN (facing the mascot) is the only light.
const A=adegan({dari:[0,1],id:'s6'});          // light comes from below/front (the screen)
const L=lembar(318,690,540,780);                 // body x 318..858
const lid=rr(372,1046,440,420,30);              // laptop lid back, cropped by the frame bottom
const lidTop=`M398 1046 H786`;
const armL=tabung([[332,976],[316,1018],[372,1046],[434,1064]],74);          // hand resting over the lid's top edge
const armR=tabung([[852,1004],[940,960],[950,866],[764,834]],74);           // hand to the sunglasses' temple
const lensL="M448 812 H566 C566 902 448 918 448 812 Z", lensR="M592 812 H710 C710 918 592 902 592 812 Z";
const fig=L.body+armL+armR;
let g='';
// 1) wall: dark ground, glow spilling from the screen around the mascot
g+=`<rect width="1080" height="1350" fill="#121116"/>`;
g+=`<radialGradient id="wallglow" cx="560" cy="1180" r="760" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F6E7D8" stop-opacity=".30"/><stop offset=".45" stop-color="#C9B8A8" stop-opacity=".10"/><stop offset="1" stop-color="#121116" stop-opacity="0"/></radialGradient>`;
g+=`<rect width="1080" height="1350" fill="url(#wallglow)"/>`;
// 2) mascot's shadow on the wall: light is low and in front, so the shadow is bigger and higher than the figure
g+=`<g transform="translate(560 1400) scale(1.22 1.3) translate(-560 -1400)">${A.bayangan(fig,{jarak:0,opasitas:.55,blur:16})}</g>`;
// 3) mascot
g+=P(L.body,OR);
g+=A.volume('badan',L.body,{dari:[560,1060],ke:[560,690],terang:'#FFE2C8',kuatTerang:.42,kuatGelap:.45});
g+=A.volume('badanBawah',L.body,{dari:[560,1050],ke:[560,1350],kuatTerang:0,kuatGelap:.62});   // below the screen's edge: out of its light
// creases (draft that survived): ridge highlight on the side facing the light (below)
const creases=["M322 1000 L450 960 L540 1010","M760 930 L700 1000 L748 1040","M612 1010 L700 1020 L860 990"];
g+=`<g clip-path="url(#s6body)">`+creases.map(d=>S(d,CHAR,4,' opacity=".14" style="mix-blend-mode:multiply"')+`<g transform="translate(0 4)">${S(d,'#FFC4A3',2.5,' opacity=".45"')}</g>`).join('')+`</g>`;
// curl
g+=A.bayangan(L.flap,{jarak:10,penerima:'s6body',opasitas:.3});
g+=P(L.flap,OFF,` stroke="${OFF}" stroke-width="2"`)+S(L.edge,OR,5);
// brows: one raised (smug)
g+=S("M452 770 Q500 752 552 764",CHAR,16)+S("M600 752 Q650 728 704 742",CHAR,16);
// sunglasses + their shadow thrown UP onto the face (light from below)
g+=A.bayangan(lensL+lensR,{jarak:14,penerima:'s6body',opasitas:.38});
g+=P(lensL,CHAR)+P(lensR,CHAR)+S("M566 818 H592",CHAR,10)+S("M708 818 L770 824",CHAR,9);
// reflection of the screen in the lenses: the good design the mascot is looking at
const refl=(x,y)=>`<g transform="translate(${x} ${y}) skewX(-8)"><rect x="0" y="0" width="58" height="34" rx="3" fill="#F6F1E7" opacity=".82"/><rect x="6" y="6" width="30" height="7" rx="2" fill="${COB}"/><rect x="6" y="17" width="20" height="4" rx="2" fill="#B7B1A7"/><rect x="38" y="16" width="14" height="13" rx="3" fill="${OR}"/></g>`;
g+=refl(478,850)+refl(622,850);
g+=S("M462 826 L486 826",'#FFFFFF',6,' opacity=".35"')+S("M606 826 L630 826",'#FFFFFF',6,' opacity=".35"');
// smirk
g+=S("M552 958 C574 978 612 976 640 946",CHAR,13);
// right arm to the sunglasses (in front of the body); its shadow falls upward onto the body
g+=A.oklusi(armR,{penerima:'s6body',opasitas:.3})+A.bayangan(armR,{jarak:12,penerima:'s6body',opasitas:.34});
g+=P(armR,OR)+A.volume('lenganKanan',armR,{dari:[820,1000],ke:[820,840],terang:'#FFE2C8',kuatTerang:.4,kuatGelap:.3});
// 4) bloom: screen light spilling over the lid's top edge onto the mascot
g+=A.pendar(`M384 1050 C450 992 740 992 800 1050 Z`,{blur:28,opasitas:.75,terang:'#FFF3E6'});
// 5) laptop lid (back) in front: dark, lit rim along the edges facing the screen light
g+=P(lid,'#24232B');
g+=`<linearGradient id="lidg" x1="0" y1="1046" x2="0" y2="1350" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#3A3944"/><stop offset="1" stop-color="#1B1A21"/></linearGradient>`+P(lid,'url(#lidg)');
g+=S(lidTop,'#FFF3E6',4,' opacity=".9"')+S("M374 1076 V1350",'#FFF3E6',2,' opacity=".35"')+S("M810 1076 V1350",'#FFF3E6',2,' opacity=".35"');
// 6) left hand over the lid's top edge (in front of the lid), lit from behind: rim on its top, contact shadow on the lid
g+=A.kontak(442,1074,42,7,{opasitas:.45});
g+=P(armL,OR)+A.volume('lenganKiri',armL,{dari:[430,1068],ke:[330,980],terang:'#FFE2C8',kuatTerang:.5,kuatGelap:.3});
const defs=`<defs>${A.klip('s6body',[L.body])}${A.defs()}</defs>`;
const svg=`<svg width="1080" height="1350" viewBox="0 0 1080 1350" role="img" data-baca="3" aria-label="Maskot kertas berkacamata hitam di balik laptop, wajahnya disinari layar; di kacamatanya terpantul desain yang sudah bagus" style="position: absolute; left: 0; top: 0; z-index: 1; ">${defs}${g}</svg>`;
const HL=`font-family: 'Bricolage Grotesque', sans-serif; font-weight: 600; letter-spacing: -0.045em; margin: 0; font-size: 112px; line-height: .9`;
const html=`${svg}<p style="${HL}; position: absolute; z-index: 3; left: 0; width: 1080px; text-align: center; top: 96px; color: #E8E3DA" data-baca="1">Desain yang jelek<br>adalah cikal bakal<br>desain yang bagus</p><div data-baca="1" style="position: absolute; left: 0; width: 1080px; top: 420px; text-align: center; z-index: 3"><span style="${HL}; display: inline-block; position: relative; background: #2747FF; color: #F6F1E7; padding: 2px 30px 16px; transform: rotate(-3deg)">dan perfect</span></div><p style="font-family: 'Plus Jakarta Sans', sans-serif; color: #B7B1A7; margin: 0; position: absolute; line-height: 1.3; letter-spacing: -0.01em; z-index: 6; left: 0; width: 1080px; text-align: center; top: 598px; font-size: 30px; font-weight: 500" data-baca="2">jadi mending kita buat yang jelek dulu terus dibagusin<br>daripada bikin yang bagus tapi ga jadi jadi.</p><p style="font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 500; font-size: 19px; letter-spacing: .02em; text-transform: uppercase; color: #E8E3DA; margin: 0; position: absolute; line-height: 1.35; z-index: 8; left: 64px; bottom: 52px">Canvas by Tuntunly</p>\n`;
let t=fs.readFileSync('s6.html','utf8');
t=t.replace(/(<div style="width: 1080px; height: 1350px; background: #E8E3DA; position: relative; overflow: hidden; font-family: 'Plus Jakarta Sans', sans-serif">\n)[\s\S]*?(<\/div>\n<\/x-dc>)/,`$1${html}$2`).replace('<div style="width: 1080px; height: 1350px; background: #E8E3DA;','<div style="width: 1080px; height: 1350px; background: #121116;');
fs.writeFileSync('s6_v2.html',t); console.log('ok');
