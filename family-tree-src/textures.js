// Draws the painting and the name faces (Arabic text is shaped by the browser)
const {chromium}=require('playwright'),fs=require('fs');
const L=JSON.parse(fs.readFileSync(__dirname+'/layout.json'));const S=900,W=L.w*S,H=L.h*S;
const X=x=>(x+L.w/2)*S,Y=z=>(L.h/2-z)*S,b64=f=>fs.readFileSync(__dirname+'/'+f).toString('base64');
const N=L.nodes,tw=L.tw*S,th=L.th*S;
const edge=([p,c])=>{const a=N[p],b=N[c],y1=Y(a[1]-.10),y2=Y(b[1]-.10),m=(y1+y2)/2;return `M${X(a[0])} ${y1}C${X(a[0])} ${m},${X(b[0])} ${m},${X(b[0])} ${y2}`};
const E=L.edges.map(edge).join('');
const draw=plain=>`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><rect width="100%" height="100%" fill="#fff1d0"/><g opacity="${plain?1:L.bg_opacity}"><rect width="100%" height="100%" fill="#fbe8bd"/>
<circle cx="${W*.86}" cy="${H*.2}" r="${H*.42}" fill="#fff3cf"/>
<path d="M0 ${H*.72}Q${W*.2} ${H*.58} ${W*.45} ${H*.73}T${W} ${H*.64}V${H}H0Z" fill="#f2cf8e"/><path d="M0 ${H*.86}Q${W*.3} ${H*.74} ${W*.6} ${H*.85}T${W} ${H*.80}V${H}H0Z" fill="#e2b469"/>
<image href="data:image/png;base64,${b64('tree.png')}" x="${W/2-H*.70}" y="${-H*.15}" width="${H*1.33}" height="${H*1.25}" preserveAspectRatio="none" style="mix-blend-mode:multiply"/></g>
</svg>`;
const F=`<style>@font-face{font-family:L;src:url(data:font/ttf;base64,${b64('lalezar.ttf')})}body{margin:0}</style>`;
const lines=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><rect width="100%" height="100%"/><path d="${E}" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"/></svg>`;
(async()=>{for(const [file,svg] of [['painting',draw()],['background',draw(1)],['lines',lines]]){const b=await chromium.launch(),p=await b.newPage({viewport:{width:Math.round(W),height:Math.round(H)}});
//@font-face{font-family:L;src:url(data:font/ttf;base64,${b64('lalezar.ttf')})}body{margin:0}</style>`;
await p.setContent(F+svg);await p.waitForTimeout(300);await p.screenshot({path:`${file}.png`});await b.close()}
const b=await chromium.launch(),p=await b.newPage(),font=F;
await p.setViewportSize({width:840,height:420});
const blob=(x,y,a,c,o=0)=>`<path transform="translate(${x} ${y}) rotate(${o})" fill="${c}" d="M${-a} 0Q${-a*.8} ${-a*.35} 0 ${-a*.3}T${a} 0Q${a*.5} ${a*.3} 0 ${a*.22}T${-a} 0Z"/>`;
for(const [i,n] of L.names.entries())for(const k of ['a','f']){const [bg,dk,lt,ink]=k=='a'?['#a9abb0','#999ba2','#b9bbbf','#2b2733']:['#62646f','#555762','#6f717c','#ffd766'];
await p.setContent(F+`<svg xmlns="http://www.w3.org/2000/svg" width="840" height="420" style="display:block"><rect width="840" height="420" fill="${bg}"/>${blob(150,95,110,lt,-8)}${blob(640,80,140,dk,6)}${blob(220,345,150,dk,4)}${blob(660,330,120,lt,-5)}<path d="M700 60l-28 42 16 26-22 34M120 300l34 18 10 34" fill="none" stroke="${dk}" stroke-width="7" stroke-linejoin="round"/>
<text x="408" y="${n.length>7?248:258}" text-anchor="middle" direction="rtl" font-family="L" font-size="${n.length>7?152:200}" fill="${ink}">${n}</text></svg>`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`name_${i}_${k}.png`})}
await b.close()})();
