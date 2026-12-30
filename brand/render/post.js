// העולם הסרוג — Instagram post renderer
// usage: node post.js <config.json>   (config = array of job objects)
// Each job: { out, layout:"A".."G", ... }  -> writes <out> at 1080x1350
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');

const BLUE = '#014586', RED = '#CA2427';

function html(c) {
  const W = c.w || 1080, H = c.h || 1350;
  const layouts = {

  // A — light editorial: photo on top, dark text on white
  A: `
  <div class="post a">
    <div class="photo">
      <img src="${c.image}">
      <div class="shade"></div>
      <img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}">
    </div>
    <div class="block">
      <div class="kicker"><span>${c.kicker}</span></div>
      <h1>${c.headline}</h1>
      ${c.sub ? `<p class="sub">${c.sub}</p>` : ''}
      <div class="foot"><span dir="ltr">${c.handle}</span></div>
    </div>
  </div>`,

  // B — full-bleed photo, gradient, white headline (DEFAULT news post)
  B: `
  <div class="post b">
    <img class="bg" src="${c.image}">
    <div class="grad"></div>
    <img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}">
    <div class="block">
      <div class="kicker"><span>${c.kicker}</span></div>
      <h1>${c.headline}</h1>
      ${c.sub ? `<p class="sub">${c.sub}</p>` : ''}
    </div>
    ${c.credit?`<div class="credit">${c.credit}</div>`:''}
    <div class="barfoot"><span dir="ltr">${c.handle}</span></div>
  </div>`,

  // C — text-only breaking card, no photo
  C: `
  <div class="post c">
    <div class="topbar"><img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}"></div>
    <div class="block">
      <div class="kicker"><span>${c.kicker}</span></div>
      <h1>${c.headline}</h1>
      ${c.sub ? `<p class="sub">${c.sub}</p>` : ''}
    </div>
    <div class="cfoot"><span dir="ltr">${c.handle}</span></div>
  </div>`,

  // D — quote card, optional cut-out portrait bottom-left
  D: `
  <div class="post d ${c.cutout?'':'nocut'}">
    <img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}">
    <div class="kicker"><span>${c.kicker}</span></div>
    <h1 class="lede">${c.headline||''}</h1>
    <div class="quote">
      <span class="qmark">&rdquo;</span>
      <p class="q1">${c.q1||''}</p><p class="q2">${c.q2||''}</p>
      <p class="q3 ${c.punch||'chip'}">${c.q3||''}</p>
    </div>
    ${c.cutout?`<img class="cut" src="${c.cutout}">`:''}
    ${c.name?`<div class="attr"><b>${c.name}</b>${c.role?`<i>${c.role}</i>`:''}</div>`:''}
    <div class="dfoot"><span dir="ltr">${c.handle}</span></div>
  </div>`,

  // E — TV chyron: studio bg, centered cut-out, blue name tag over red bar
  E: `
  <div class="post e">
    <div class="studio"></div>
    <img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}">
    ${c.cutout?`<img class="cut" src="${c.cutout}">`:''}
    <div class="lower">
      ${c.name?`<div class="nametag">${c.name}${c.role?`<i>${c.role}</i>`:''}</div>`:''}
      <div class="redbar">${(c.lines||[]).map(l=>`<span>${l}</span>`).join('')}</div>
    </div>
    <div class="efoot"><span dir="ltr">${c.handle}</span></div>
  </div>`,

  // F — wide photo band + dark news block (best for low-res landscape photos)
  F: `
  <div class="post f">
    <div class="photo">
      <img src="${c.image}">
      ${c.nofade?'':'<div class="fade"></div>'}
      ${(c.logoOnBlock||c.noLogo)?'':`<img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}">`}
    </div>
    <div class="block">
      ${c.logoOnBlock?`<img class="blocklogo" src="${c.logo||'../logo/logo-horizontal-color.png'}">`:''}
      <div class="kicker"><span>${c.kicker}</span></div>
      <h1>${c.headline}</h1>
      ${c.sub ? `<p class="sub">${c.sub}</p>` : ''}
    </div>
    <div class="ffoot"><span dir="ltr">${c.handle}</span></div>
  </div>`,

  // H — two ranked lists side by side (names, polls, standings)
  H: `
  <div class="post h ${c.image?'withband':''}">
    ${c.image?`<div class="photo"><img src="${c.image}"><div class="fade"></div>
      <img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}"></div>`
     :`<div class="topbar"><img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}"></div>`}
    <div class="block">
      <div class="kicker"><span>${c.kicker}</span></div>
      <h1>${c.headline}</h1>
      <div class="cols">${(c.cols||[]).map(col=>`<div class="col">
        <div class="colhead">${col.title}</div>
        ${col.rows.map((r,i)=>`<div class="row${i?'':' top'}"><span class="rank">${i+1}</span><span class="nm">${r[0]}</span><span class="ct">${r[1]||''}</span></div>`).join('')}
      </div>`).join('<div class="cvr"></div>')}</div>
      ${c.note?`<p class="note">${c.note}</p>`:''}
    </div>
    <div class="hfoot"><span dir="ltr">${c.handle}</span></div>
  </div>`,
  // G — number / data card, needs no photo
  G: `
  <div class="post g ${c.image?'withband':''}">
    ${c.image?`<div class="photo"><img src="${c.image}"><div class="fade"></div>
      <img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}"></div>`
     :`<div class="topbar"><img class="logo" src="${c.logo||'../logo/logo-horizontal-color.png'}"></div>`}
    <div class="block">
      <div class="kicker"><span>${c.kicker}</span></div>
      <div class="stats">${(c.stats||[]).map((st,i)=>`<div class="stat${i?' alt':''}"><div class="big">${st.n}</div><div class="slbl">${st.t}</div></div>`).join('<div class="vr"></div>')}</div>
      ${c.label?`<h1 class="lbl">${c.label}</h1>`:''}
      ${c.quote ? `<div class="qbar"><b>${c.quote}</b></div>` : ''}
      ${c.names ? `<div class="names">${c.names.map(n=>`<span>${n}</span>`).join('')}</div>` : ''}
      ${c.attr ? `<div class="attr">${c.attr}</div>` : ''}
    </div>
    <div class="gfoot"><span dir="ltr">${c.handle}</span></div>
  </div>`
  };

  return `<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<link rel="stylesheet" href="../fonts/hebrew-fonts.css">
<style>@font-face{font-family:'Haim';src:url('../userfont/HaimClassic-Bold.ttf') format('truetype');font-weight:700}</style>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:${W}px;height:${H}px;font-family:Heebo,Assistant,sans-serif;background:#fff}
body .post h1{font-family:${c.font||"'Haim',Heebo"};font-weight:${c.fw||700};
  -webkit-text-stroke:${c.stroke||0}px currentColor;paint-order:stroke fill}
body .kicker span{font-family:${c.kfont||c.font||"'Haim',Heebo"};font-weight:${c.kfw||700}}
.post{width:${W}px;height:${H}px;position:relative;overflow:hidden;background:#fff}

/* ---------- layout A ---------- */
.a .photo{position:relative;width:100%;height:${Math.round(H*0.58)}px;overflow:hidden;background:#222}
.a .photo img:not(.logo){width:100%;height:100%;object-fit:cover;display:block}
.a .shade{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,.45) 0%,rgba(0,0,0,0) 32%)}
.a .logo{position:absolute;top:42px;right:46px;width:330px;filter:drop-shadow(0 3px 14px rgba(0,0,0,.45))}
.a .block{padding:46px 56px 0;height:${Math.round(H*0.42)}px;display:flex;flex-direction:column}
.a h1{font-size:78px;line-height:1.08;letter-spacing:-.022em;color:#10141c}
.a .sub{margin-top:24px;font-family:Heebo;font-weight:400;font-size:35px;line-height:1.42;color:#4a5160}
.a .foot{margin-top:auto;padding-bottom:40px;display:flex;align-items:center;gap:22px}
.a .foot span{font-weight:700;font-size:30px;color:${BLUE}}

/* ---------- layout B (default) ---------- */
.b .bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;
  object-position:${c.focus||'center 28%'}}
.b .grad{position:absolute;inset:0;background:linear-gradient(to bottom,
  rgba(2,16,34,.62) 0%, rgba(2,16,34,.08) 26%, rgba(2,16,34,.45) 58%, rgba(2,16,34,.93) 100%)}
.b .logo{position:absolute;top:46px;right:50px;width:${c.logoW||364}px;
  filter:drop-shadow(0 4px 20px rgba(0,0,0,.55))}
.b .block{position:absolute;left:56px;right:56px;bottom:150px}
.b h1{font-size:${c.hSize||82}px;line-height:1.07;letter-spacing:-.022em;color:#fff;
  text-shadow:0 2px 24px rgba(0,0,0,.5)}
.b .sub{margin-top:26px;font-family:Heebo;font-weight:400;font-size:34px;line-height:1.42;
  color:#d7e4f3;text-shadow:0 2px 14px rgba(0,0,0,.5)}
.b .barfoot{position:absolute;left:0;right:0;bottom:0;height:86px;background:${BLUE};
  display:flex;align-items:center;padding:0 56px;box-shadow:0 -4px 18px rgba(0,0,0,.3)}
.b .credit{position:absolute;left:18px;bottom:104px;font-family:Heebo;font-weight:400;
  font-size:19px;color:rgba(255,255,255,.62);letter-spacing:.01em;
  text-shadow:0 1px 6px rgba(0,0,0,.9)}
.b .barfoot span{font-weight:700;font-size:30px;color:#fff;opacity:.95}
.b .barfoot::after{content:"";position:absolute;top:0;right:0;width:34%;height:7px;background:${RED}}

/* ---------- layout C (text-only) ---------- */
.c{background:radial-gradient(120% 92% at 22% 64%, #0a5aa8 0%, ${BLUE} 38%, #012c56 72%, #02182f 100%);
  display:flex;flex-direction:column}
.c .topbar{padding:58px 56px 0;flex:none}
.c .topbar .logo{width:368px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.5))}
.c .block{padding:0 56px 96px;flex:1;display:flex;flex-direction:column;justify-content:center}
.c h1{font-size:${c.hSize||90}px;line-height:1.08;letter-spacing:-.02em;color:#fff}
.c .sub{margin-top:34px;font-family:Heebo;font-weight:400;font-size:34px;line-height:1.45;color:#9fc2e8}
.c .cfoot{position:absolute;left:0;right:0;bottom:0;height:96px;background:${RED};
  display:flex;align-items:center;padding:0 56px}
.c .cfoot span{font-weight:700;font-size:31px;color:#fff}

/* ---------- layout D (quote) ---------- */
.d{background:radial-gradient(120% 90% at 85% 0%, #0a5aa8 0%, ${BLUE} 42%, #012c56 100%)}
.d .logo{position:absolute;top:50px;right:52px;width:344px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.5))}
.d .kicker{position:absolute;top:184px;right:56px}
.d .lede{position:absolute;top:250px;right:56px;left:56px;font-size:44px;line-height:1.26;color:#bcd6f2}
.d .quote{position:absolute;top:360px;right:56px;left:420px}
.d .qmark{display:block;font-family:'Haim',Heebo;font-size:120px;line-height:.6;color:${RED};opacity:.9}
.d .quote p{font-family:'Haim',Heebo;font-weight:700;color:#fff;font-size:92px;line-height:1.1;
  letter-spacing:-.02em;margin-top:10px}
.d .q3.chip{display:inline-block;background:${RED};padding:6px 22px 12px;border-radius:10px}
.d .q3.rule{display:inline-block;border-bottom:9px solid ${RED};padding-bottom:12px}
.d .cut{position:absolute;left:-170px;bottom:0;height:762px;width:auto;
  filter:drop-shadow(-18px 0 42px rgba(0,0,0,.35))}
.d .attr{position:absolute;right:56px;bottom:150px}
.d .attr b{display:block;font-weight:800;font-size:40px;color:#fff}
.d .attr i{display:block;font-style:normal;font-weight:400;font-size:29px;color:#9fc2e8;margin-top:6px}
.d .dfoot{position:absolute;left:0;right:0;bottom:0;height:88px;background:${BLUE};
  display:flex;align-items:center;padding:0 56px}
.d .dfoot span{font-weight:700;font-size:30px;color:#fff;opacity:.95}
.d .dfoot::after{content:"";position:absolute;top:0;right:0;width:33%;height:7px;background:${RED}}
/* D without a portrait */
.d.nocut{display:flex;flex-direction:column;justify-content:center;padding:200px 56px 190px}
.d.nocut .kicker,.d.nocut .lede,.d.nocut .attr{position:static;right:auto;left:auto;top:auto;bottom:auto}
.d.nocut .quote{position:relative;top:auto;right:auto;left:auto;margin-top:40px}
.d.nocut .q2,.d.nocut .q3{font-size:100px;line-height:1.12}
.d.nocut .q1:empty,.d.nocut .q2:empty,.d.nocut .lede:empty{display:none}
.d.nocut .attr{margin-top:46px}

/* ---------- layout E (TV chyron) ---------- */
.e .studio{position:absolute;inset:0;
  background:radial-gradient(78% 58% at 50% 26%, #1d6ab5 0%, #0d3f78 38%, #06203f 72%, #04101f 100%)}
.e .logo{position:absolute;top:46px;right:50px;width:344px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.5))}
.e .cut{position:absolute;left:50%;transform:translateX(-50%);bottom:300px;height:830px;width:auto;
  filter:drop-shadow(0 18px 46px rgba(0,0,0,.45))}
.e .lower{position:absolute;left:0;right:0;bottom:104px}
.e .nametag{display:inline-block;margin:0 46px 0 0;background:${BLUE};color:#fff;font-weight:800;
  font-size:32px;padding:12px 26px 14px;border-radius:9px 9px 0 0}
.e .nametag i{font-style:normal;font-weight:400;opacity:.8;margin-right:12px;font-size:27px}
.e .redbar{background:${RED};padding:22px 46px 28px;box-shadow:0 10px 34px rgba(0,0,0,.45)}
.e .redbar span{display:block;font-family:'Haim',Heebo;font-weight:700;color:#fff;
  font-size:64px;line-height:1.14;letter-spacing:-.005em}
.e .redbar span+span{margin-top:6px}
.e .efoot{position:absolute;left:0;right:0;bottom:0;height:88px;background:${BLUE};
  display:flex;align-items:center;padding:0 56px}
.e .efoot span{font-weight:700;font-size:30px;color:#fff;opacity:.95}

/* ---------- layout F (photo band + news block) ---------- */
.f{background:linear-gradient(to bottom, #04213f 0%, #021a33 55%, #01101f 100%);
  display:flex;flex-direction:column}
.f .photo{position:relative;width:100%;height:${c.bandH||607}px;overflow:hidden;flex:none}
.f .photo img:not(.logo){width:100%;height:100%;object-fit:cover;
  object-position:${c.focus||'center 30%'};display:block}
.f .fade{position:absolute;left:0;right:0;bottom:0;height:190px;
  background:linear-gradient(to bottom, rgba(4,33,63,0) 0%, rgba(4,33,63,.55) 48%, #04213f 100%)}
.f .logo{position:absolute;top:42px;right:46px;width:344px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.6))}
.f .block{padding:0 56px 104px;flex:1;display:flex;flex-direction:column;justify-content:center}
.f h1{font-size:${c.hSize||78}px;line-height:1.1;letter-spacing:-.02em;color:#fff}
.f .sub{margin-top:28px;font-family:Heebo;font-weight:400;font-size:33px;line-height:1.45;color:#9fc2e8}
.f .blocklogo{width:344px;align-self:flex-start;margin-bottom:46px;
  filter:drop-shadow(0 4px 18px rgba(0,0,0,.5))}
.f .ffoot{position:absolute;left:0;right:0;bottom:0;height:88px;background:${BLUE};
  display:flex;align-items:center;padding:0 56px;box-shadow:0 -4px 18px rgba(0,0,0,.3)}
.f .ffoot span{font-weight:700;font-size:30px;color:#fff;opacity:.95}
.f .ffoot::after{content:"";position:absolute;top:0;right:0;width:33%;height:7px;background:${RED}}

/* ---------- layout G (number card) ---------- */
.g{background:radial-gradient(118% 88% at 18% 74%, #0a5aa8 0%, ${BLUE} 34%, #012c56 68%, #02182f 100%);
  display:flex;flex-direction:column}
.g .topbar{padding:56px 56px 0;flex:none}
.g .photo{position:relative;width:100%;height:${c.bandH||560}px;overflow:hidden;flex:none}
.g .photo img:not(.logo){width:100%;height:100%;object-fit:cover;
  object-position:${c.focus||'center 45%'};display:block}
.g .photo .fade{position:absolute;left:0;right:0;bottom:0;height:${c.fadeH||330}px;
  background:linear-gradient(to bottom,
    rgba(1,37,74,0) 0%, rgba(1,37,74,.07) 20%, rgba(1,37,74,.20) 38%,
    rgba(1,37,74,.42) 55%, rgba(1,37,74,.68) 71%, rgba(1,37,74,.88) 85%,
    rgba(1,37,74,.98) 95%, rgb(1,37,74) 100%)}
.g .photo .logo{position:absolute;top:40px;right:46px;width:330px;
  filter:drop-shadow(0 4px 18px rgba(0,0,0,.6))}
.g.withband{background:linear-gradient(to bottom,
  rgb(1,37,74) 0%, rgb(1,37,74) ${(((c.bandH||560)/H)*100).toFixed(2)}%,
  #012c56 ${((((c.bandH||560)/H)*100)+26).toFixed(2)}%, #02182f 100%)}
.g.withband .block{padding:${c.blockTop||26}px 56px ${c.blockBot||104}px;justify-content:${c.blockAlign||'center'}}
.g .topbar .logo{width:368px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.5))}
.g .block{padding:0 56px 118px;flex:1;display:flex;flex-direction:column;justify-content:center}
.g .stats{display:flex;align-items:flex-start;gap:${c.statGap||40}px}
.g .stat{flex:1}
.g .vr{width:2px;align-self:stretch;background:linear-gradient(to bottom,rgba(255,255,255,0),
  rgba(255,255,255,.3) 22%,rgba(255,255,255,.3) 78%,rgba(255,255,255,0))}
.g .big{font-family:${c.numFont||'Heebo'};font-weight:900;color:#fff;font-size:${c.bigSize||196}px;
  line-height:.9;letter-spacing:-.04em;text-shadow:0 12px 44px rgba(0,0,0,.45)}
.g .stat.alt .big{color:#7fb2e8;text-shadow:0 10px 34px rgba(0,0,0,.35)}
.g .slbl{margin-top:20px;font-weight:600;font-size:${c.slblSize||35}px;line-height:1.28;
  color:#fff;letter-spacing:-.01em}
.g .stat.alt .slbl{color:#9fc2e8;font-weight:500}
.g h1.lbl{margin-top:14px;font-size:${c.lblSize||62}px;line-height:1.1;letter-spacing:-.02em;color:#fff}
.g .names{margin-top:44px;display:flex;flex-wrap:wrap;gap:13px}
.g .names span{display:inline-block;background:rgba(255,255,255,.11);
  border:1px solid rgba(255,255,255,.28);color:#dce9fa;font-weight:600;font-size:28px;
  padding:10px 21px 13px;border-radius:999px}
.g .qbar{margin-top:46px;align-self:flex-start;background:${RED};padding:18px 34px 25px;
  border-radius:12px;box-shadow:0 12px 36px rgba(0,0,0,.42)}
.g .qbar b{font-family:${c.qfont||"'Haim',Heebo"};font-weight:700;color:#fff;font-size:${c.qSize||60}px;
  line-height:1.12;display:block}
.g .attr{margin-top:24px;font-weight:700;font-size:34px;color:#d2e3f7}
.g .gfoot{position:absolute;left:0;right:0;bottom:0;height:88px;background:${BLUE};
  display:flex;align-items:center;padding:0 56px;box-shadow:0 -4px 18px rgba(0,0,0,.3)}
.g .gfoot span{font-weight:700;font-size:30px;color:#fff;opacity:.95}
.g .gfoot::after{content:"";position:absolute;top:0;right:0;width:33%;height:7px;background:${RED}}

/* ---------- layout H (two ranked lists) ---------- */
.h{background:radial-gradient(118% 86% at 16% 76%, #0a5aa8 0%, ${BLUE} 34%, #012c56 68%, #02182f 100%);
  display:flex;flex-direction:column}
.h .topbar{padding:54px 56px 0;flex:none}
.h .photo{position:relative;width:100%;height:${c.bandH||520}px;overflow:hidden;flex:none}
.h .photo img:not(.logo){width:100%;height:100%;object-fit:cover;
  object-position:${c.focus||'center 35%'};display:block}
.h .photo .fade{position:absolute;left:0;right:0;bottom:0;height:${c.fadeH||330}px;
  background:linear-gradient(to bottom,
    rgba(1,37,74,0) 0%, rgba(1,37,74,.07) 20%, rgba(1,37,74,.20) 38%,
    rgba(1,37,74,.42) 55%, rgba(1,37,74,.68) 71%, rgba(1,37,74,.88) 85%,
    rgba(1,37,74,.98) 95%, rgb(1,37,74) 100%)}
.h .photo .logo{position:absolute;top:40px;right:46px;width:330px;
  filter:drop-shadow(0 4px 18px rgba(0,0,0,.6))}
.h.withband{background:linear-gradient(to bottom,
  rgb(1,37,74) 0%, rgb(1,37,74) ${(((c.bandH||520)/H)*100).toFixed(2)}%,
  #012c56 ${((((c.bandH||520)/H)*100)+26).toFixed(2)}%, #02182f 100%)}
.h.withband .block{padding:${c.blockTop||26}px 56px ${c.blockBot||104}px;justify-content:flex-start}
.h.withband h1{margin-bottom:${c.hGap||24}px}
.h.withband .colhead{font-size:36px;padding-bottom:11px;margin-bottom:4px}
.h.withband .row{padding:11px 0}
.h.withband .row.top{padding:12px 18px;margin:3px 0 4px}
.h.withband .note{margin-top:${c.noteGap||24}px;font-size:25px;line-height:1.36}
.h .topbar .logo{width:356px;filter:drop-shadow(0 4px 18px rgba(0,0,0,.5))}
.h .block{padding:0 56px 112px;flex:1;display:flex;flex-direction:column;justify-content:center}
.h h1{font-size:${c.hSize||72}px;line-height:1.08;letter-spacing:-.02em;color:#fff;margin-bottom:40px}
.h .cols{display:flex;align-items:flex-start;gap:${c.colGap||36}px}
.h .col{flex:1}
.h .cvr{width:2px;align-self:stretch;background:linear-gradient(to bottom,rgba(255,255,255,0),
  rgba(255,255,255,.26) 16%,rgba(255,255,255,.26) 84%,rgba(255,255,255,0))}
.h .colhead{font-family:'Haim',Heebo;font-weight:700;font-size:40px;color:#7fb2e8;
  padding-bottom:14px;margin-bottom:6px;border-bottom:2px solid rgba(255,255,255,.22)}
.h .row{display:flex;align-items:baseline;gap:16px;padding:15px 0;
  border-bottom:1px solid rgba(255,255,255,.12)}
.h .row:last-child{border-bottom:none}
.h .row.top{background:linear-gradient(to left, rgba(41,120,200,.50), rgba(41,120,200,.14));
  border-bottom:none;border-radius:12px;padding:16px 18px;margin:4px 0 6px;
  box-shadow:inset 0 0 0 1px rgba(140,190,245,.42)}
.h .row.top .rank{width:40px;color:#fff;font-size:33px}
.h .row.top .nm{font-size:${c.topSize||54}px;color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.35)}
.h .row.top .ct{color:#d6e7fa;font-weight:700}
.h .rank{width:36px;flex:none;font-weight:900;font-size:31px;color:#5e93cc}
.h .nm{flex:1;font-family:'Haim',Heebo;font-weight:700;font-size:${c.nmSize||48}px;color:#fff;
  letter-spacing:-.01em}
.h .ct{font-weight:600;font-size:27px;color:#9fc2e8}
.h .note{margin-top:34px;font-family:Heebo;font-weight:400;font-size:28px;line-height:1.42;color:#9fc2e8}
.h .hfoot{position:absolute;left:0;right:0;bottom:0;height:88px;background:${BLUE};
  display:flex;align-items:center;padding:0 56px;box-shadow:0 -4px 18px rgba(0,0,0,.3)}
.h .hfoot span{font-weight:700;font-size:30px;color:#fff;opacity:.95}
.h .hfoot::after{content:"";position:absolute;top:0;right:0;width:33%;height:7px;background:${RED}}

/* ---------- kicker (shared) ---------- */
.kicker{margin-bottom:26px}
.kicker span{display:inline-block;background:${RED};color:#fff;font-weight:800;font-size:27px;
  letter-spacing:.06em;padding:11px 22px 12px;border-radius:7px}
.c .kicker span,.g .kicker span{background:#fff;color:${BLUE}}
</style></head><body>${layouts[c.layout]}</body></html>`;
}

(async () => {
  const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch();
  for (const job of cfg) {
    if (!layoutOk(job)) { console.error('!! unknown layout:', job.layout, 'for', job.out); continue; }
    const f = `_tmp_${job.out}.html`;
    fs.writeFileSync(f, html(job));
    const p = await b.newPage({ viewport:{width:job.w||1080, height:job.h||1350}, deviceScaleFactor:1 });
    await p.goto('file://' + path.resolve(f));
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(350);
    await p.screenshot({ path: job.out });
    await p.close();
    console.log('->', job.out);
  }
  await b.close();
})();

function layoutOk(j){ return ['A','B','C','D','E','F','G','H'].includes(j.layout); }
