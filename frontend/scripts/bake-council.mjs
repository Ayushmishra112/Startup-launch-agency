// Bakes the council artwork into public/council. The app only ships the images.
//   cd frontend && npm install --no-save react-peeps@0.1.10 playwright && node scripts/bake-council.mjs
import fs from "node:fs";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const React = require("react");
const R = require("react-dom/server");
const m = require("react-peeps");
const P = m.default;
const { chromium } = require("playwright");
const OUT = new URL("../public/council/", import.meta.url);

const INK='#2b1a12';
// id, pose, hair, facial hair, glasses, skin, robe, hair colour
const CAST=[
 ['mara','Whatever','Bun',null,null,'#f0c29a','#a8322a','#3a2318'],
 ['theo','Paper','ShortWavy','Goatee',null,'#e8b48c','#b07a1e','#5a321a'],
 ['amara','Dress','Afro',null,null,'#8d5a3b','#1f6f6a','#1d110b'],
 ['kai','ArmsCrossed','Pomp','MoustacheThin',null,'#f2cba5','#35603a','#8a4b1f'],
 ['sofia','PocketShirt','LongCurly',null,null,'#c68a5e','#2a4a8f','#24130c'],
 ['jonas','Turtleneck','FlatTop',null,'GlassRoundThick','#7a4a30','#53618a','#17100c'],
 ['elena','PoloSweater','LongBangs',null,null,'#efc09b','#b9541f','#6b3114'],
 ['rowan','PointingUp','ShortVolumed','Full','GlassRound','#e7b592','#5b3a6e','#8d8177']];
const FACES={calm:'Calm',talk:'Explaining',think:'Blank',worry:'Concerned',glad:'Smile'};
const VB={x:'-320',y:'-120',width:'1500',height:'1600'}, W=450,H=480;
function svg(c,face){
 const [id,pose,hair,beard,glasses,skin,robe,hairc]=c;
 let s=R.renderToStaticMarkup(React.createElement(P,{style:{},body:pose,face,hair,facialHair:beard||undefined,accessory:glasses||undefined,strokeColor:INK,backgroundColor:skin,viewBox:VB}));
 s=s.replace(/^<svg[^>]*>/,`<svg xmlns="http://www.w3.org/2000/svg" width="${W*2}" height="${H*2}" viewBox="${VB.x} ${VB.y} ${VB.width} ${VB.height}">`);
 // thick filled areas get their own colour; thin lines stay ink (morphological opening)
 const f=(n,col,r)=>`<filter id="${n}" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -3 0 0 3 0" result="k"/><feComposite in="k" in2="SourceAlpha" operator="in" result="ink"/><feMorphology in="ink" operator="erode" radius="${r}"/><feMorphology operator="dilate" radius="${r+1}" result="o"/><feFlood flood-color="${col}"/><feComposite in2="o" operator="in"/><feComposite in2="ink" operator="in"/></filter>`;
 return {s,filters:f('robe',robe,9)+f('hairf',hairc,9)};
}
/* ---------- the room ---------- */
function room(){
 const V=[720,265];let s=`<svg width="1440" height="700" viewBox="0 0 1440 700"><defs>
 <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9835a"/><stop offset="1" stop-color="#d3b485"/></linearGradient>
 <linearGradient id="sideL" x1="0" x2="1"><stop offset="0" stop-color="#4a2f1d"/><stop offset="1" stop-color="#9a7450"/></linearGradient>
 <linearGradient id="sideR" x1="1" x2="0"><stop offset="0" stop-color="#3a2417"/><stop offset="1" stop-color="#8d6946"/></linearGradient>
 <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5f86a8"/><stop offset=".55" stop-color="#b9c4bd"/><stop offset="1" stop-color="#f3cd8c"/></linearGradient>
 <radialGradient id="glow" cx="720" cy="270" r="520" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ffe3a8" stop-opacity=".45"/><stop offset="1" stop-color="#ffe3a8" stop-opacity="0"/></radialGradient>
 <radialGradient id="vig" cx="50%" cy="48%" r="68%"><stop offset=".55" stop-color="#1d0d05" stop-opacity="0"/><stop offset="1" stop-color="#1d0d05" stop-opacity=".7"/></radialGradient>
 <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" seed="7"/><feColorMatrix values="0 0 0 0 .35 0 0 0 0 .2 0 0 0 0 .1 0 0 0 .55 0"/></filter>
 <filter id="blotch"><feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="4" seed="3"/><feColorMatrix values="0 0 0 0 .3 0 0 0 0 .17 0 0 0 0 .08 0 0 0 .9 -.3"/></filter></defs>
 <rect width="1440" height="700" fill="url(#wall)"/>`;
 /* ceiling */
 s+=`<polygon points="0,0 1440,0 1080,92 360,92" fill="#6b4a2f"/>`;
 const rows=[0,24,45,63,79,92],edge=y=>360*y/92;
 for(let r=0;r<rows.length-1;r++){const y1=rows[r],y2=rows[r+1],n=8;
  for(let c=0;c<n;c++){const x=(y,i)=>edge(y)+(1440-2*edge(y))*i/n;
   const q=[[x(y1,c)+10-r,y1+4],[x(y1,c+1)-10+r,y1+4],[x(y2,c+1)-10+r,y2-3],[x(y2,c)+10-r,y2-3]];
   s+=`<polygon points="${q.join(" ")}" fill="#3f2817" stroke="#a87f50" stroke-width="2"/>`}}
 /* side walls and tapestries */
 s+=`<polygon points="0,0 360,92 360,520 0,700" fill="url(#sideL)"/><polygon points="1440,0 1080,92 1080,520 1440,700" fill="url(#sideR)"/>`;
 for(const side of [0,1]){const X=t=>side?1440-360*t:360*t,top=t=>92*t,bot=t=>700-180*t,Y=(t,v)=>top(t)+(bot(t)-top(t))*v;
  [[.06,.3,"#5a1f1a"],[.4,.62,"#23463c"],[.72,.91,"#5a1f1a"]].forEach(([a,b,col])=>{
   const q=(va,vb,pad)=>[[X(a+pad),Y(a+pad,va)],[X(b-pad),Y(b-pad,va)],[X(b-pad),Y(b-pad,vb)],[X(a+pad),Y(a+pad,vb)]].join(" ");
   s+=`<polygon points="${q(.17,.66,0)}" fill="${col}" stroke="#c9a15f" stroke-width="3"/><polygon points="${q(.2,.63,.018)}" fill="none" stroke="#c9a15f" stroke-width="1.5" opacity=".7"/>`;
   for(let i=1;i<4;i++)for(let j=0;j<6;j++){const t=a+(b-a)*i/4,v=.24+.36*j/5;s+=`<circle cx="${X(t)}" cy="${Y(t,v)}" r="${3.6-2*t}" fill="#d7ad66" opacity=".55"/>`}})}
 /* back wall and windows */
 s+=`<rect x="360" y="92" width="720" height="428" fill="url(#wall)"/><rect x="360" y="92" width="720" height="16" fill="#7c5a39"/><rect x="360" y="108" width="720" height="5" fill="#d8bb8a"/>`;
 const win=(x,y,w,h,arch,id)=>{const d=arch?`M${x} ${y+w/2}a${w/2} ${w/2} 0 0 1 ${w} 0V${y+h}H${x}Z`:`M${x} ${y}h${w}v${h}H${x}Z`;const hz=y+h*.66;
  return `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#sky)"/>
  <path d="M${x} ${hz}q${w*.25} -34 ${w*.5} -8t${w*.5} -22V${y+h}H${x}Z" fill="#7e93a0"/><path d="M${x} ${hz+22}q${w*.3} -26 ${w*.6} -4t${w*.4} -10V${y+h}H${x}Z" fill="#59714f"/>
  <path d="M${x} ${hz+46}q${w*.4} -18 ${w} 6V${y+h}H${x}Z" fill="#3f5236"/><path d="M${x+w*.45} ${hz+22}q18 24 -8 ${h}h26q-10 -40 -6 -${h}Z" fill="#a9c2c4" opacity=".8"/>
  ${[.14,.24,.83].map((f,i)=>`<ellipse cx="${x+w*f}" cy="${hz+16+i*5}" rx="6" ry="${24-i*3}" fill="#26341f"/>`).join("")}</g>
  <path d="${d}" fill="none" stroke="#e1c794" stroke-width="12"/><path d="${d}" fill="none" stroke="#6d4a2c" stroke-width="3"/>`};
 s+=win(440,190,130,250,false,"w1")+win(870,190,130,250,false,"w2")+win(625,150,190,290,true,"w3");
 s+=`<path d="M592 208q128 -112 256 0" fill="none" stroke="#7c5a39" stroke-width="14"/><path d="M592 208q128 -112 256 0" fill="none" stroke="#e1c794" stroke-width="5"/>`;
 /* floor */
 s+=`<polygon points="360,520 1080,520 1440,700 0,700" fill="#7a5236"/>`;
 for(let i=-9;i<=9;i++)s+=`<path d="M${720+i*46} 520L${720+i*124} 700" stroke="#5a3a24" stroke-width="2"/>`;
 [540,568,610,668].forEach(y=>s+=`<path d="M0 ${y}H1440" stroke="#5a3a24" stroke-width="2"/>`);
 s+=`<rect width="1440" height="700" fill="url(#glow)"/><rect width="1440" height="700" filter="url(#blotch)" opacity=".55"/><rect width="1440" height="700" filter="url(#grain)" opacity=".5"/><rect width="1440" height="700" fill="url(#vig)"/>`;
 /* the founder's chair */
 s+=`<g transform="translate(75 372)"><path d="M10 150V22q40 -34 80 0V150" fill="#5c3720" stroke="#2b1a12" stroke-width="3"/><path d="M22 140V36q28 -22 56 0v104" fill="#7d2c22"/><circle cx="10" cy="20" r="8" fill="#c9a15f"/><circle cx="90" cy="20" r="8" fill="#c9a15f"/></g>`;
 return s+"</svg>";
}
/* ---------- the table ---------- */
function table(){
 let s=`<svg width="1440" height="700" viewBox="0 0 1440 700" style="z-index:3"><defs>
 <linearGradient id="fold" x1="0" x2="1"><stop offset="0" stop-color="#8a6a46" stop-opacity="0"/><stop offset=".5" stop-color="#8a6a46" stop-opacity=".34"/><stop offset=".62" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#8a6a46" stop-opacity="0"/></linearGradient>
 <linearGradient id="drop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6ecd6"/><stop offset="1" stop-color="#cdb38a"/></linearGradient></defs>`;
 for(const x of [140,420,720,1020,1300])s+=`<path d="M${x-12} 620h24l10 68h-44Z" fill="#3b2314"/><path d="M${x-42} 688h84l8 10h-100Z" fill="#2b180d"/>`;
 s+=`<ellipse cx="720" cy="697" rx="700" ry="12" fill="#1d0d05" opacity=".35"/>`;
 let hem="M46 520H1394L1406 628";for(let x=1406;x>60;x-=75)hem+=`q-37 ${x%150>70?20:10} -75 0`;
 s+=`<path d="${hem}L34 628Z" fill="url(#drop)" stroke="#a98a5e" stroke-width="1.5"/>`;
 for(let x=52;x<1370;x+=96)s+=`<path d="M${x+18} 524h40l12 112h-68Z" fill="url(#fold)"/>`;
 s+=`<polygon points="58,500 1382,500 1396,524 44,524" fill="#fff7e4" stroke="#bfa273"/><path d="M50 540H1390" stroke="#9e2b1f" stroke-width="3" opacity=".55"/><path d="M50 547H1390" stroke="#2a4a8f" stroke-width="1.5" opacity=".5"/>`;
 for(const x of [198,492,948,1243]){s+=`<g transform="translate(${x} 466)"><path d="M-9 46h18l-4 -6h-10Z" fill="#b8862f"/><rect x="-4" y="14" width="8" height="28" fill="#f4e6c6"/></g>`}
 for(const x of [342,642,798,1094]){s+=`<g transform="translate(${x} 488)"><path d="M-11 0h22q-1 16 -11 17q-10 -1 -11 -17Z" fill="#c9d4d2" opacity=".85" stroke="#6d7f80"/><path d="M-8 6h16q-2 9 -8 10q-6 -1 -8 -10Z" fill="#7a1f27"/><path d="M0 17v9M-8 27h16" stroke="#6d7f80" stroke-width="2"/></g>`}
 for(const [x,y] of [[240,516],[540,512],[900,514],[1125,517]])s+=`<ellipse cx="${x}" cy="${y}" rx="17" ry="9" fill="#c4883f"/><path d="M${x-10} ${y-3}q10 -6 20 0" stroke="#e8bd7a" stroke-width="2.5" fill="none"/>`;
 return s+"</svg>";
}
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 700 }, deviceScaleFactor: 2 });
await page.setContent("<body></body>");
const save = (name, dataUrl) => fs.writeFileSync(new URL(name, OUT), Buffer.from(dataUrl.split(",")[1], "base64"));
fs.mkdirSync(OUT, { recursive: true });

for (const c of CAST) {
  for (const [key, face] of Object.entries(FACES)) {
   const {s,filters}=svg(c,face);
   const url = await page.evaluate(async({s,filters,W,H})=>{
    const doc=new DOMParser().parseFromString(s,'image/svg+xml'),root=doc.documentElement;
    const NS='http://www.w3.org/2000/svg';const defs=doc.createElementNS(NS,'defs');
    defs.innerHTML=filters;root.prepend(defs);
    // body is the group translated down by 459; everything else is the head
    const groups=[...root.querySelectorAll('g')].filter(g=>!g.closest('defs'));
    const body=groups.find(g=>(g.getAttribute('transform')||'').replace(/\s+/g,' ').startsWith('translate(0 459)'));
    const paint=(node,id)=>{const paths=[...node.querySelectorAll('path')];for(const path of paths){const fill=(path.getAttribute('fill')||'').toLowerCase();
      if(fill==='#2b1a12'){const clone=path.cloneNode(true);const wrap=doc.createElementNS(NS,'g');wrap.setAttribute('filter',`url(#${id})`);wrap.appendChild(clone);path.after(wrap)}}};
    if(body){paint(body,'robe')}
    const head=groups.filter(g=>g!==body&&!body?.contains(g)&&!g.contains(body));
    const top=head.filter(g=>!head.some(o=>o!==g&&o.contains(g)));
    top.forEach(g=>paint(g,'hairf'));
    const url='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(new XMLSerializer().serializeToString(doc));
    const img=new Image();await new Promise((ok,no)=>{img.onload=ok;img.onerror=no;img.src=url});
    const cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d');g.drawImage(img,0,0,W,H);
    // candle-lit modelling: warm from the upper left, shade to the lower right
    g.globalCompositeOperation='source-atop';const lg=g.createLinearGradient(0,0,W,H);lg.addColorStop(0,'rgba(255,214,150,.20)');lg.addColorStop(.5,'rgba(255,214,150,0)');lg.addColorStop(1,'rgba(40,16,8,.34)');g.fillStyle=lg;g.fillRect(0,0,W,H);
    return cv.toDataURL('image/webp',.92);
   },{s,filters,W,H});
    save(`${c[0]}-${key}.webp`, url);
  }
}

for (const [name, svgText] of [["room", room()], ["table", table()]]) {
  await page.setContent(`<body style="margin:0;background:transparent">${svgText}</body>`);
  const png = await page.screenshot({ omitBackground: true });
  const url = await page.evaluate(async (src) => {
    const img = new Image();
    await new Promise((ok, no) => { img.onload = ok; img.onerror = no; img.src = src; });
    const canvas = document.createElement("canvas");
    canvas.width = img.width;
    canvas.height = img.height;
    canvas.getContext("2d").drawImage(img, 0, 0);
    return canvas.toDataURL("image/webp", 0.82);
  }, `data:image/png;base64,${png.toString("base64")}`);
  save(`${name}.webp`, url);
}
await browser.close();
