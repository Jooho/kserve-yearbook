/* Dependency-free 1080x1350 Canvas poster. The preview is the exact PNG. */
(() => {
"use strict";
const W=1080,H=1350;
const palette={
 journey:{bg:"#f4edda",ink:"#183a3a",muted:"#4e6a62",accent:"#2b7867",line:"#a6b6a8",highlight:"#dbc18a",panel:"#e6e5d3"},
 impact:{bg:"#132c35",ink:"#f6eddb",muted:"#b7d0c9",accent:"#a9dfca",line:"#577b79",highlight:"#f1bd71",panel:"#20424a"}
};
function number(n){return new Intl.NumberFormat("en-US").format(n||0)}
function text(c,s,x,y,{size=28,font="sans-serif",weight="normal",color="#000",align="left"}={}){
 c.font=weight+" "+size+"px "+font;c.fillStyle=color;c.textAlign=align;c.textBaseline="alphabetic";c.fillText(String(s),x,y);
}
function fit(c,s,x,y,max,opts){
 let size=opts.size;
 do {c.font=(opts.weight||"normal")+" "+size+"px "+(opts.font||"sans-serif");if(c.measureText(String(s)).width<=max)break;size-=2;}while(size>16);
 let label=String(s); if(c.measureText(label).width>max){while(label.length&&c.measureText(label+"…").width>max)label=label.slice(0,-1);label+="…"}
 text(c,label,x,y,{...opts,size});
}
function line(c,x,y,x2,y2,color,width=1){c.strokeStyle=color;c.lineWidth=width;c.beginPath();c.moveTo(x,y);c.lineTo(x2,y2);c.stroke()}
function wrap(c,s,x,y,max,size,color,maxLines=2){
 c.font=size+"px sans-serif";let words=String(s).split(/\s+/),lines=[],v="";
 for(const word of words){if(c.measureText((v+" "+word).trim()).width>max&&v){lines.push(v);v=word}else v=(v+" "+word).trim()}
 if(v)lines.push(v);if(lines.length>maxLines){lines=lines.slice(0,maxLines);let last=lines[maxLines-1];while(c.measureText(last+"…").width>max-6&&last.length)last=last.slice(0,-1);lines[maxLines-1]=last+"…"}
 lines.forEach((l,i)=>fit(c,l,x,y+i*(size+8),max,{size,color}));return lines.length;
}
function circle(c,x,y,r,fill,stroke){c.beginPath();c.arc(x,y,r,0,Math.PI*2);if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.lineWidth=2;c.strokeStyle=stroke;c.stroke()}}
function rect(c,x,y,w,h,fill){c.fillStyle=fill;c.fillRect(x,y,w,h)}
function seed(s){let n=2166136261;for(let i=0;i<s.length;i++)n=Math.imul(n^s.charCodeAt(i),16777619);return n>>>0}
function motif(c,p,kind,x,y,w,h){
 c.save();c.beginPath();c.rect(x,y,w,h);c.clip();
 const rnd=seed(kind);const cx=x+w*.56,cy=y+h*.51;
 c.globalAlpha=.65;
 for(let i=0;i<9;i++){
  c.strokeStyle=i%3===0?p.highlight:p.accent;c.lineWidth=i%3===0?2.5:1;
  c.beginPath();c.ellipse(cx,cy,45+i*15,24+i*12,(rnd%9)*.16+i*.32,0,Math.PI*2);c.stroke();
 }
 c.globalAlpha=1;
 for(let i=0;i<7;i++){
  let a=i*2.399+(rnd%360)*Math.PI/180,r=32+i*13,px=cx+Math.cos(a)*r,py=cy+Math.sin(a)*r;
  circle(c,px,py,5+i%3,i%3===0?p.highlight:p.accent);
 }
 circle(c,cx,cy,21,p.bg,p.accent);line(c,cx-10,cy,cx+10,cy,p.accent,2);line(c,cx,cy-10,cx,cy+10,p.accent,2);
 c.restore();
}
function image(url){
 return new Promise(resolve=>{
  if(!url||!/^https:\/\/avatars\.githubusercontent\.com\//i.test(url)){resolve(null);return}
  const im=new Image();im.crossOrigin="anonymous";let done=false;
  const finish=v=>{if(done)return;done=true;clearTimeout(timer);resolve(v)};
  const timer=setTimeout(()=>finish(null),1800);im.onload=()=>finish(im);im.onerror=()=>finish(null);im.src=url;
 });
}
function avatar(c,im,person,p,x,y){
 circle(c,x,y,61,p.panel,p.accent);c.save();c.beginPath();c.arc(x,y,54,0,Math.PI*2);c.clip();
 if(im){let m=Math.min(im.naturalWidth,im.naturalHeight);c.drawImage(im,(im.naturalWidth-m)/2,(im.naturalHeight-m)/2,m,m,x-54,y-54,108,108)}
 else{text(c,person.login.slice(0,2).toUpperCase(),x,y+17,{size:44,weight:"bold",color:p.accent,align:"center"})}c.restore();
}
function metric(c,p,x,y,value,label,w=420){
 fit(c,number(value),x,y,w,{size:70,font:"Georgia",color:p.ink});fit(c,label,x,y+34,w,{size:23,weight:"bold",color:p.muted});
}
function bestRank(r){return Object.entries(r.ranks||{}).filter(([,v])=>v.population>=10&&v.top_percent<=20).sort((a,b)=>a[1].top_percent-b[1].top_percent||a[0].localeCompare(b[0]))[0]}
function journeyTitle(r){
 if(r.newcomer)return ["A new voice.","A lasting mark."];
 if(r.stats.newcomers>=3)return ["You lifted","others up."];
 if(r.stats.reviewed>r.stats.merged)return ["Better code.","Together."];
 return ["You showed up.","You built it."];
}
function impactTitle(r){
 if(r.badges.includes("Review Champion"))return ["The Review","Champion"];
 if(r.badges.includes("Inference Builder"))return ["The Inference","Builder"];
 if(r.badges.includes("Helping Hand"))return ["The Community","Connector"];
 if(r.badges.includes("Knowledge Keeper"))return ["The Knowledge","Keeper"];
 if(r.stats.reviewed>r.stats.merged)return ["The Thoughtful","Reviewer"];
 if(r.stats.merged)return ["The Open Source","Builder"];
 return ["The Open Source","Explorer"];
}
async function draw(canvas,r,meta,mode,community,stillCurrent=()=>true){
 const img=await image(r.avatar);
 if(!stillCurrent())return false;
 canvas.width=W;canvas.height=H;const c=canvas.getContext("2d");const p=palette[mode]||palette.journey;
 rect(c,0,0,W,H,p.bg);
 // Fine paper texture, deterministically scattered, no external assets.
 let z=seed(r.login);c.fillStyle=p.ink;c.globalAlpha=.035;
 for(let i=0;i<1800;i++){z=(Math.imul(z,1664525)+1013904223)>>>0;let x=z%W;z=(Math.imul(z,1664525)+1013904223)>>>0;c.fillRect(x,z%H,2,2)}c.globalAlpha=1;
 rect(c,0,0,16,H,p.accent);rect(c,1040,0,40,H,p.panel);
 text(c,"K/SERVE",65,72,{size:38,weight:"bold",color:p.ink});text(c,"YEARBOOK",1010,52,{size:23,weight:"bold",color:p.muted,align:"right"});
 text(c,String(meta.year),1010,90,{size:36,font:"Georgia",color:p.accent,align:"right"});line(c,65,115,1010,115,p.line,2);
 avatar(c,img,r,p,127,202);fit(c,r.name||r.login,209,203,785,{size:52,font:"Georgia",color:p.ink});
 fit(c,"@"+r.login,209,242,765,{size:27,color:p.muted});
 const modeName=mode==="journey"?"MY JOURNEY":"MY IMPACT";
 text(c,modeName,65,322,{size:22,weight:"bold",color:p.accent});
 const heads=mode==="journey"?journeyTitle(r):impactTitle(r);
 fit(c,heads[0],65,404,710,{size:83,font:"Georgia",color:p.ink});
 fit(c,heads[1],65,487,710,{size:83,font:"Georgia",weight:"italic",color:p.accent});
 motif(c,p,r.login+":"+(r.badges||[])[0],790,300,220,220);
 const rank=bestRank(r);
 let banner=mode==="impact"&&rank?("TOP "+rank[1].top_percent+"% "+(rank[0]==="reviewed"?"OF REVIEW CONTRIBUTORS":"OF MERGED-PR AUTHORS")):
  mode==="journey"&&r.newcomer?"FIRST MERGED PR IN "+meta.year:((r.badges||[])[0]||"KServe contributor").toUpperCase();
 rect(c,65,522,945,58,p.panel);fit(c,banner,86,560,900,{size:24,weight:"bold",color:mode==="impact"?p.highlight:p.accent});
 let cells=mode==="journey"?[
  [r.stats.merged,"PRs merged"],[r.stats.reviewed,"PRs reviewed"],[r.stats.collaborators,"People you worked with"],[r.stats.weeks,"Active weeks"]
 ]:[
  [r.stats.merged,"PRs merged"],[r.stats.reviewed,"PRs reviewed"],[community.release_data_available?r.stats.releases:0,"First-release credits"],[r.stats.newcomers,"New authors reviewed"],[r.stats.collaborators,"Collaborators"]
 ];
 // Zeroes are not celebrated as achievements; substitute meaningful positive metrics where possible.
 const alternatives=[[r.stats.opened,"PRs opened"],[r.stats.issues,"Issues opened"],[r.stats.weeks,"Active weeks"],[r.stats.approved,"PRs with positive review"],[r.stats.releases,"First-release credits"]];
 const unique=[];for(const m of [...cells,...alternatives])if(m[0]>0&&!unique.some(k=>k[1]===m[1])&&(m[1]!=="First-release credits"||community.release_data_available))unique.push(m);
 const shown=unique.slice(0,4);
 if(shown.length){shown.forEach((m,i)=>metric(c,p,65+(i%2)*485,673+Math.floor(i/2)*130,m[0],m[1],440));}
 line(c,65,856,1010,856,p.line,2);
 if(mode==="journey"&&r.first){
  text(c,"YOUR FIRST MERGED PR",65,897,{size:23,weight:"bold",color:p.accent});
  const date=new Date(r.first.date).toLocaleDateString("en-US",{year:"numeric",month:"long",day:"numeric",timeZone:"UTC"});
  fit(c,date,65,941,945,{size:38,font:"Georgia",color:p.ink});
  wrap(c,r.first.title||"Your first contribution to KServe",65,979,945,23,p.muted,2);
  if(r.first_reviewer)fit(c,"Your first reviewer: @"+r.first_reviewer,65,1050,940,{size:25,color:p.ink});
 }else{
  text(c,mode==="impact"?"WHERE YOU MADE AN IMPACT":"YOUR CONNECTIONS",65,897,{size:23,weight:"bold",color:p.accent});
  const items=mode==="impact"?(r.components||[]).slice(0,3):(r.collaborators||[]).slice(0,3);
  if(items.length)items.forEach((it,i)=>{
   const name=mode==="impact"?it.name:"@"+it.login;
   fit(c,name,65,943+i*43,690,{size:27,color:p.ink});
   text(c,number(it.count)+" PR"+(it.count===1?"":"s"),1010,943+i*43,{size:24,color:p.muted,align:"right"});
  });
  else wrap(c,"Your participation helps keep the community moving.",65,948,900,27,p.muted,2);
 }
 if(mode==="impact"&&r.collaborators?.length){fit(c,"Worked with: "+r.collaborators.slice(0,3).map(a=>"@"+a.login).join(" · "),65,1080,945,{size:20,color:p.muted})}
 const badges=(r.badges||[]).slice(0,3).join("  /  ");
 if(badges)fit(c,badges,65,1104,945,{size:23,weight:"bold",color:mode==="impact"?p.highlight:p.accent});
 line(c,65,1137,1010,1137,p.line,2);
 text(c,mode==="journey"?"Every contributor belongs.":"You made open inference better.",65,1193,{size:40,font:"Georgia",weight:"italic",color:p.ink});
 text(c,"#KServeWrapped"+meta.year,65,1238,{size:24,weight:"bold",color:p.accent});
 text(c,"Data through "+String(meta.as_of||"").slice(0,10)+" UTC",65,1285,{size:17,color:p.muted});
 if(meta.demo)text(c,"DEMO · FICTIONAL DATA",1010,1285,{size:19,weight:"bold",color:p.accent,align:"right"});
 else {const source=typeof location!=="undefined"?location.host+location.pathname.replace(/index\.html$/,""):"KServe community";fit(c,source,1010,1285,560,{size:17,weight:"bold",color:p.muted,align:"right"})}
 return true;
}
window.YearbookPoster={draw};
})();
