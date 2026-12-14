const fs=require('fs');
const I=require('../../../claude/vibedesign/engine/core/ilustrasi.js');
const {telur,tabung,lipatSudut,adegan}=I;
const OFF='#F6F1E7',OR='#FF5A1F',OR_L='#FF8A5C',PAPER='#E8E3DA',CHAR='#17161C',COB='#2747FF',W='#FFFFFF';
const P=(d,fill,extra='')=>`<path d="${d}" fill="${fill}"${extra}/>`;
const S=(d,c,w,extra='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
function mata(cx,cy,rx,ry,gx,gy,pr){ const px=cx+gx*(rx-pr-4),py=cy+gy*(ry-pr-4);
  return P(telur(cx,cy,rx,ry),W)+P(telur(px,py,pr*.95,pr),CHAR)+P(telur(px+pr*.38,py-pr*.42,pr*.3,pr*.32),W);}
// brand sheet body (front view, curl top-right) -> {body, flapD, flapEdge}
function lembar(x,y,w,h){const k=Math.min(w,h)*0.3;
 const body=`M${x+18} ${y+6} C${x+w*0.3} ${y} ${x+w*0.5} ${y-2} ${x+w-k} ${y-2} C${x+w-k*0.6} ${y+k*0.4} ${x+w-k*0.3} ${y+k*0.7} ${x+w+2} ${y+k} C${x+w+6} ${y+h*0.45} ${x+w+10} ${y+h*0.8} ${x+w+6} ${y+h} L${x-4} ${y+h} C${x-8} ${y+h*0.7} ${x-6} ${y+h*0.35} ${x} ${y+24} C${x} ${y+12} ${x+6} ${y+7} ${x+18} ${y+6} Z`;
 const edge=`M${x+w-k} ${y-2} C${x+w-k*0.82} ${y+k*0.55} ${x+w-k*0.4} ${y+k*0.92} ${x+w+2} ${y+k}`;
 const flap=edge+` C${x+w-k*0.3} ${y+k*0.7} ${x+w-k*0.6} ${y+k*0.4} ${x+w-k} ${y-2} Z`;
 return {body,flap,edge};}
const SUB=(file,re,rep)=>{let t=fs.readFileSync(file,'utf8');const n=t.replace(re,rep);if(n===t)throw new Error('no match '+file+' '+re);return n;};

/* ================= SLIDE 2: crossed arms, shading, mouth ================= */
{
 const A=adegan({dari:[-0.6,-1],id:'s2'});
 const body="M618 846 C741.0 840 835.0 838 929.0 838 C985.4 896.4 1027.7 938.7 1072 981.0 C1076 1155.0 1080 1400.0 1076 1540 L596 1540 C592 1330.0 594 1085.0 600 864 C600 852 606 847 618 846 Z";
 const flap="M929.0 838 C954.38 917.55 1013.6 969.72 1072 981.0 C1027.7 938.7 985.4 896.4 929.0 838 Z";
 const armA=tabung([[612,1082],[700,1062],[810,1066],[922,1098]],64);
 const armB=tabung([[1062,1094],[990,1118],[862,1130],[722,1116]],66);
 const lensL="M704.0 920.0 H792.8 C792.8 992.0 704.0 1004.0 704.0 920.0 Z", lensR="M807.2 920.0 H896.0 C896.0 1004.0 807.2 992.0 807.2 920.0 Z";
 let g='';
 g+=P(body,OR);
 g+=A.bayangan(flap,{jarak:9,penerima:'s2body'});
 g+=P(flap,OFF,' stroke="#F6F1E7" stroke-width="2"')+S("M929.0 838 C954.38 917.55 1013.6 969.72 1072 981.0",OR,5);
 g+=A.bayangan(lensL+lensR,{jarak:7,penerima:'s2body',opasitas:.22});
 g+=P(lensL,CHAR)+P(lensR,CHAR)+S("M792.8 924.8 H807.2",CHAR,9.6)+S("M716.0 934.4 L740.0 934.4","#FFFFFF66",7.2);
 g+=S("M718 878 Q747.0 866.0 776 870",CHAR,13)+S("M826 862 Q855.0 847.0 884 856",CHAR,13);
 g+=S("M778 1014 C796 1028 820 1025 836 1003",CHAR,11);           // smirk, fully above the arms
 g+=A.oklusi(armA,{penerima:'s2body'})+A.bayangan(armA,{jarak:11,penerima:'s2body',opasitas:.34});
 g+=P(armA,OR);
 g+=A.oklusi(armB,{penerima:'s2recv'})+A.bayangan(armB,{jarak:12,penerima:'s2recv',opasitas:.36});
 g+=P(armB,OR);
 const defs=`<defs>${A.klip('s2body',[body])}${A.klip('s2recv',[body,armA])}${A.defs()}</defs>`;
 const svg=`<svg width="1110" height="1350" viewBox="0 0 1110 1350" role="img" aria-label="Maskot berkacamata hitam, tangan bersedekap di dada" style="font-family: 'Plus Jakarta Sans', sans-serif; position: absolute; left: -141px; top: 67px; z-index: 1; width: 1220px; height: 1516px">${defs}${g}</svg>`;
 let t=fs.readFileSync('s2.html','utf8');
 for(const [y,a,b,c,d,e] of [['288','299.0','303.5','308.0','297.2','302.6'],['568','579.0','583.5','588.0','577.2','582.6']]){t=t.split(`892.0 ${y} C902.8 ${a} 906.4 ${b} 912 ${c}`).join(`892.0 ${y} C899.2 ${d} 904.6 ${e} 912 ${c}`);t=t.split(`C904.6 ${e} 899.2 ${d} 892.0 ${y} Z" fill="#E8E3DA">`).join(`C904.6 ${e} 899.2 ${d} 892.0 ${y} Z" fill="#F6F1E7" stroke="#F6F1E7" stroke-width="1.5">`);}
 t=t.replace(/<svg width="1080" height="1350" viewBox="0 0 1080 1350" role="img" aria-label="Maskot berkacamata[\s\S]*?<\/svg>/,svg);
 fs.writeFileSync('s2_new.html',t);
}

/* ================= SLIDE 4: one light, shadows from geometry ================= */
{
 const A=adegan({dari:[-0.7,-1],id:'s4'});
 const wall="M0 0 H1080 V1004 L-40 1030 Z", desk="M-40 1030 L1120 1004 L1180 1400 L-100 1400 Z";
 const bezel="M392 470 H950 C966 470 976 480 976 496 V872 C976 888 966 898 950 898 H392 C376 898 366 888 366 872 V496 C366 480 376 470 392 470 Z";
 const neck="M640 880 H700 L712 1006 H628 Z", base="M560 1004 C600 994 740 994 780 1004 C784 1016 556 1018 560 1004 Z";
 const body="M190 861 C280 855 380 852 480 856 C512 858 530 872 536 900 C548 1040 556 1200 560 1400 L70 1400 C64 1220 66 1100 70 980 Z";
 const lip=lipatSudut({sudut:[78,868],a:[190,861],b:[70,980],bulat:14,lengkung:.06});
 const arm=tabung([[470,1034],[540,1062],[590,1100],[634,1140]],84);
 const mouse="M650 1158 C650 1128 700 1126 704 1154 C708 1184 650 1188 650 1158 Z";
 const pencil="M0 -16 H140 L174 0 L140 16 H0 Q-10 0 0 -16 Z";
 let g='';
 g+=P(desk,'#C9BFB0')+S("M-40 1030 L1120 1004",'#B5AA99',6);
 g+=A.bayangan(bezel+neck,{jarak:30,penerima:'s4wall',opasitas:.16});     // monitor ~30px from the wall
 g+=A.bayangan(base,{jarak:8,penerima:'s4desk',opasitas:.22});
 g+=A.kontak(670,1009,118,6,{penerima:'s4desk',opasitas:.32});
 g+=P(neck,'#2A2933')+P(base,'#2A2933');
 // monitor + editor UI (unchanged)
 g+=P(bezel,CHAR)+`<rect x="388" y="492" width="566" height="384" rx="6" fill="#EFEBE4"></rect><rect x="388" y="492" width="566" height="30" rx="6" fill="#DAD3C8"></rect><rect x="402" y="503" width="10" height="8" rx="2" fill="#B9B0A2"></rect><rect x="424" y="503" width="10" height="8" rx="2" fill="#B9B0A2"></rect><rect x="446" y="503" width="10" height="8" rx="2" fill="#B9B0A2"></rect><rect x="834" y="500" width="64" height="14" rx="7" fill="#2747FF"></rect><rect x="388" y="522" width="40" height="354" fill="#E2DCD2"></rect>`
  +[538,572,606,640,674,708].map(y=>`<rect x="399" y="${y}" width="18" height="18" rx="4" fill="#C3BAAC"></rect>`).join('')
  +`<rect x="836" y="522" width="118" height="354" fill="#E2DCD2"></rect>`
  +[542,568,594,620,646,672,698,724].map((y,i)=>`<rect x="850" y="${y}" width="${i%2?70:90}" height="9" rx="4" fill="#C9C1B4"></rect>`).join('')
  +`<rect x="524" y="560" width="248" height="300" fill="#0000000F"></rect><rect x="520" y="556" width="248" height="300" fill="#FFFFFF"></rect><rect x="642.0" y="684.0" width="4" height="44" fill="#2747FF"></rect><text x="520" y="546" font-family="Plus Jakarta Sans, sans-serif" font-size="13" fill="#8A8276">Halaman 1</text>`;
 // pencil lying on the desk: contact shadow along its length
 g+=`<g transform="translate(760 1090) rotate(-8)">${A.bayangan(pencil,{jarak:6,opasitas:.26})}<path d="${pencil}" fill="#2747FF"></path><path d="M140 -16 L174 0 L140 16 Z" fill="#E8E3DA"></path><path d="M162 -6 L174 0 L162 6 Z" fill="#17161C"></path></g>`;
 // mascot: body shadow on the desk (body stands just in front of the desk edge)
 g+=A.bayangan(body,{jarak:46,penerima:'s4desk',opasitas:.16});
 g+=A.bayangan(arm,{jarak:10,penerima:'s4desk',opasitas:.26});        // forearm resting on desk
 g+=A.kontak(678,1180,34,6,{penerima:'s4desk',opasitas:.35});       // mouse
 g+=P(mouse,CHAR);
 g+=P(arm,OR);
 g+=P(body,OR);
 g+=`<g clip-path="url(#s4body)"><path d="M546 916 C570.64 916 568 980 546 980 C524 980 521.36 916 546 916 Z" fill="#FFFFFF"></path><path d="M556 928 C567.2 928 566 952 556 952 C546 952 544.8 928 556 928 Z" fill="#17161C"></path><path d="M520 902 Q540 894 562 904" fill="none" stroke="#17161C" stroke-width="12" stroke-linecap="round"></path></g>`;
 g+=A.bayangan(lip.lidah,{jarak:7,penerima:'s4body',opasitas:.24});
 g+=P(lip.lidah,OR_L);
 const defs=`<defs>${A.klip('s4wall',[wall])}${A.klip('s4desk',[desk])}${A.klip('s4body',[body])}${A.defs()}</defs>`;
 const svg=`<svg width="1080" height="1350" viewBox="0 0 1080 1350" role="img" aria-label="Maskot duduk membelakangi kamera di depan komputer; layar editor desain menampilkan satu halaman putih kosong dengan kursor menunggu" style="position: absolute; left: 0; top: 0; z-index: 1; ">${defs}${g}</svg>`;
 let t=fs.readFileSync('s4.html','utf8');
 t=t.replace(/<svg width="1080" height="1350" viewBox="0 0 1080 1350" role="img" aria-label="Maskot duduk[\s\S]*?<\/svg>/,svg);
 fs.writeFileSync('s4_new.html',t);
}

/* ================= SLIDE 5: fold only ================= */
{
 const A=adegan({dari:[-0.6,-1],id:'s5'});
 const oldBody="M560 900 C700 884 860 878 1000 884 C1040 886 1062 900 1070 930 C1084 1080 1092 1240 1096 1400 L540 1400 C532 1240 534 1080 540 940 C542 914 548 902 560 900 Z";
 const body="M636 891 C760 882 880 879 1000 884 C1040 886 1062 900 1070 930 C1084 1080 1092 1240 1096 1400 L540 1400 C532 1240 534 1100 538 978 Z";
 const lip=lipatSudut({sudut:[543,903],a:[636,891],b:[538,978],bulat:12,lengkung:.06});
 let t=fs.readFileSync('s5.html','utf8');
 t=t.split(oldBody).join(body);
 t=t.replace(/<path d="M560 900 C600 930 620 980 616 1040 C590 1000 560 970 540 958 C542 926 548 904 560 900 Z" fill="#FF8A5C"><\/path>/,'');
 // flap after the face group so it sits in front of the head
 t=t.replace('<g clip-path="url(#v6s5body)">','<g clip-path="url(#v6s5body)"><g transform="translate(0 34)">').replace(/(<g clip-path="url\(#v6s5body\)"><g transform="translate\(0 34\)">[\s\S]*?<\/g>)/,'$1</g>');
 t=t.replace(/(<g clip-path="url\(#v6s5body\)"><g transform="translate\(0 34\)">[\s\S]*?<\/g><\/g>)/,`$1${A.bayangan(lip.lidah,{jarak:7,penerima:'v6s5body',opasitas:.24})}<path d="${lip.lidah}" fill="#FF8A5C"></path>`);
 t=t.replace('</clipPath></defs>','</clipPath>'+A.defs()+'</defs>');
 fs.writeFileSync('s5_new.html',t);
}

/* ================= SLIDE 6: stage + mascot presenting the conclusion ================= */
{
 const A=adegan({dari:[-0.6,-1],id:'s6'});
 const L=lembar(330,722,500,720);
 const armL=tabung([[356,968],[300,900],[250,820],[218,736]],78);
 const armR=tabung([[806,968],[862,900],[904,820],[930,736]],78);
 const fig=L.body+armL+armR;
 let g='';
 // stage: spotlight rings behind the mascot (tints of the paper, no third colour)
 g+=`<circle cx="580" cy="1440" r="740" fill="#E2DCD1"/><circle cx="580" cy="1440" r="590" fill="#DCD5C9"/><circle cx="580" cy="1440" r="440" fill="#D5CDBF"/>`;
 g+=A.bayangan(fig,{jarak:40,opasitas:.13});                     // mascot stands ~40px in front of the backdrop
 g+=P(L.body,OR);
 // creases of the unfolded draft: valley (dark, multiply) + ridge (light) on the side facing the light
 const creases=["M334 1010 L470 1070 L560 1012 L700 1104 L838 1052","M336 1250 L500 1172 L620 1310","M760 980 L702 1046 L742 1130"];
 g+=`<g clip-path="url(#s6body)">`+creases.map(d=>S(d,CHAR,5,' opacity=".16" style="mix-blend-mode:multiply"')+`<g transform="translate(-3 -4)">${S(d,OR_L,3)}</g>`).join('')+`</g>`;
 g+=A.oklusi(armL+armR,{penerima:'s6body'})+A.bayangan(armL+armR,{jarak:10,penerima:'s6body',opasitas:.32});
 g+=P(armL,OR)+P(armR,OR);
 // curl flap + its shadow on the body
 g+=A.bayangan(L.flap,{jarak:9,penerima:'s6body',opasitas:.24});
 g+=P(L.flap,OFF,' stroke="#F6F1E7" stroke-width="2"')+S(L.edge,OR,5);
 // face: big eyes looking up at the conclusion, brows high, open grin
 g+=mata(522,840,42,52,-0.15,-0.7,21)+mata(638,836,42,52,-0.05,-0.72,21);
 g+=S("M478 768 Q515 742 556 756",CHAR,15)+S("M600 752 Q640 736 680 754",CHAR,15);
 const mx=580,my=912,s=1.55;
 g+=P(`M${mx-30*s} ${my-4*s} C${mx-26*s} ${my+34*s} ${mx+26*s} ${my+34*s} ${mx+30*s} ${my-6*s} C${mx+10*s} ${my+2*s} ${mx-10*s} ${my+2*s} ${mx-30*s} ${my-4*s} Z`,CHAR);
 g+=P(`M${mx-12*s} ${my+20*s} C${mx-6*s} ${my+11*s} ${mx+10*s} ${my+11*s} ${mx+15*s} ${my+19*s} C${mx+6*s} ${my+27*s} ${mx-6*s} ${my+27*s} ${mx-12*s} ${my+20*s} Z`,'#E0451A');
 // pop marks at the hands (celebration), cobalt ink
 const pop=(x,y,dir)=>[[0.45*dir,-0.95],[0.85*dir,-0.6],[1*dir,-0.12]].map(([vx,vy])=>{const l=Math.hypot(vx,vy);vx/=l;vy/=l;return S(`M${x+vx*58} ${y+vy*58} L${x+vx*92} ${y+vy*92}`,COB,9);}).join('');
 // no action lines (vibedesign HND-02)
 const defs=`<defs>${A.klip('s6body',[L.body])}${A.defs()}</defs>`;
 const svg=`<svg width="1080" height="1350" viewBox="0 0 1080 1350" role="img" data-baca="3" aria-label="Maskot kertas oranye dengan bekas remasan berdiri di panggung, kedua tangan terangkat merayakan, mata menatap ke kalimat kesimpulan di atasnya" style="position: absolute; left: 0; top: 0; z-index: 1; ">${defs}${g}</svg>`;
 const HL=`font-family: 'Bricolage Grotesque', sans-serif; font-weight: 600; letter-spacing: -0.045em; margin: 0; position: absolute; font-size: 112px; line-height: .9; z-index: 3`;
 const html=`${svg}<p style="${HL}; mix-blend-mode: multiply; left: 0; width: 1080px; text-align: center; top: 96px; color: #2747FF" data-baca="1">Desain yang jelek<br>adalah cikal bakal<br>desain yang bagus</p><div data-baca="1" style="position: absolute; left: 0; width: 1080px; top: 420px; text-align: center; z-index: 3"><span style="${HL.replace('position: absolute; ','')}; display: inline-block; position: relative; background: #2747FF; color: #E8E3DA; padding: 2px 30px 16px; transform: rotate(-3deg)">dan perfect</span></div><p style="font-family: 'Plus Jakarta Sans', sans-serif; color: #17161C; margin: 0; position: absolute; line-height: 1.3; letter-spacing: -0.01em; z-index: 6; mix-blend-mode: multiply; left: 0; width: 1080px; text-align: center; top: 598px; font-size: 30px; font-weight: 500" data-baca="2">jadi mending kita buat yang jelek dulu terus dibagusin<br>daripada bikin yang bagus tapi ga jadi jadi.</p><p style="font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 500; font-size: 19px; letter-spacing: .02em; text-transform: uppercase; color: #17161C; margin: 0; position: absolute; line-height: 1.35; z-index: 8; mix-blend-mode: multiply; left: 64px; bottom: 52px">Canvas by Tuntunly</p>\n`;
 let t=fs.readFileSync('s6.html','utf8');
 t=t.replace(/(<div style="width: 1080px; height: 1350px; background: #E8E3DA; position: relative; overflow: hidden; font-family: 'Plus Jakarta Sans', sans-serif">\n)[\s\S]*?(<\/div>\n<\/x-dc>)/,`$1${html}$2`);
 fs.writeFileSync('s6_new.html',t);
}
console.log('built');
