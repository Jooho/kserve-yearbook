(() => {
"use strict";
const $=s=>document.querySelector(s), el=(tag,content,cls)=>{const x=document.createElement(tag);if(content!==undefined)x.textContent=content;if(cls)x.className=cls;return x};
let data,selected,renderCounter=0,shareSnapshot=null;
const status=$("#lookup-status"),shareStatus=$("#share-status"),fmt=n=>new Intl.NumberFormat("en-US").format(n||0);
const handle=s=>String(s||"").trim().replace(/^@/,"").toLowerCase();
function valid(s){return /^[a-z\d](?:[a-z\d-]{0,37}[a-z\d])?$/i.test(s)}
function lookup(login,scroll=true){
 const normalized=handle(login);if(!valid(normalized)){status.textContent="Enter a valid GitHub handle.";return}
 const r=data?.people.find(p=>handle(p.login)===normalized);
 if(!r){selected=null;renderCounter++;resetShare();$("#result").hidden=true;status.textContent="No matching contributor in this edition. Check your handle or the dates covered.";return}
 selected=r;$("#handle").value=r.login;status.textContent="Your year is ready.";$("#result").hidden=false;
 $("#result-title").textContent=r.name||r.login;
 $("#result-summary").textContent="@"+r.login+" · "+(r.newcomer?"First merged PR in "+data.meta.year:"KServe contributor");
 const rules=new Map((data.achievement_rules||[]).map(v=>[v.name,v]));
 const b=$("#badge-list");b.replaceChildren(...r.badges.map(v=>{const rule=rules.get(v),badge=el("span",(rule?.icon?rule.icon+" ":"")+v);if(rule)badge.title=rule.rule;return badge}));
 setURL();render();if(scroll)$("#result").scrollIntoView({behavior:"smooth",block:"start"});
}
function setURL(){if(!selected)return;history.replaceState(null,"",YearbookShare.personalURL(location.href,selected.login))}
async function render(){
 if(!selected)return;
 const serial=++renderCounter;resetShare();shareStatus.textContent="";
 const s=selected;try{
  const ok=await YearbookPoster.draw($("#poster"),s,data.meta,data.community,()=>serial===renderCounter,data.people,undefined,data.achievement_rules);
  if(ok){
   const blob=await new Promise(resolve=>$("#poster").toBlob(resolve,"image/png"));
   if(serial!==renderCounter)return;
   if(!blob)throw Error("PNG encoding failed");
   let url=YearbookShare.personalURL(location.href,s.login),name=YearbookShare.filename(data.meta.year,s.login);
   shareSnapshot={blob,name,url,caption:YearbookShare.caption(data.meta,s,url,YearbookPoster.profileMode(s))};
   $("#share-caption").value=shareSnapshot.caption;$("#share-caption").disabled=false;$("#copy-caption").disabled=false;
   $("#download").disabled=false;$("#copy-png").disabled=false;$("#linkedin-share").disabled=false;
   updateShareLinks();
   try{if(typeof File!=="undefined"&&navigator.share&&navigator.canShare){
    shareSnapshot.file=new File([blob],name,{type:"image/png"});
    $("#native-share").hidden=!navigator.canShare({files:[shareSnapshot.file]});
   }}catch(e){$("#native-share").hidden=true}
   $("#poster").setAttribute("aria-label",s.name+" yearbook poster: "+s.stats.merged+" merged PRs and "+s.stats.reviewed+" reviewed PRs.");
  }
 }catch(e){shareStatus.textContent="Could not render the card. Please try again.";console.error(e)}
}
function avatar(r){const im=el("img");im.loading="lazy";im.alt="";if(/^https:\/\/avatars\.githubusercontent\.com\//i.test(r.avatar||""))im.src=r.avatar;im.addEventListener("error",()=>im.remove());return im}
function personButton(p){const b=el("button",undefined,"person");b.type="button";if(p.avatar)b.append(avatar(p));b.append(el("span",p.name||p.login),el("span","@"+p.login));b.addEventListener("click",()=>lookup(p.login));return b}
function showBoard(id,people){const list=$(id);list.replaceChildren();for(const p of people){const li=el("li"),b=el("button");b.type="button";b.append(el("span",String(p.rank).padStart(2,"0"),"rank"),el("span",p.name||p.login,"name"),el("strong",fmt(p.count)));b.addEventListener("click",()=>lookup(p.login));li.append(b);list.append(li)}if(!people.length)list.append(el("li","No qualifying activity in this edition."))}
function showEdition(){
 const m=data.meta,c=data.community;
 $("#achievement-rules").replaceChildren(...(data.achievement_rules||[]).map(v=>{const item=el("div",undefined,"achievement-rule");item.append(el("strong",v.icon+" "+v.name),el("p",v.rule));return item}));
 $("#hero-year").textContent=String(m.year);$("#edition").textContent="KServe community · "+m.year+" edition"+(m.demo?" · DEMO":"");document.title="KServe Yearbook "+m.year;
 $("#scope").textContent=m.repositories.length+" repositories · "+m.from.slice(0,10)+" to "+m.as_of.slice(0,10)+" UTC"+(c.stable_releases!==undefined?" · "+fmt(c.stable_releases)+" stable releases":"");
 $("#class-title").textContent="Class of "+m.year;
 const nums=$("#numbers");nums.replaceChildren();for(const [n,l] of [[c.contributors,"Active contributors"],[c.newcomers,"First-time PR authors"],[c.merged,"Merged PRs"],[c.reviewed,"Reviewer–PR count"]]){
  const d=el("div",undefined,"num");d.append(el("strong",fmt(n)),el("span",l));nums.append(d)}
 const nc=$("#newcomers");const all=data.people.filter(p=>p.newcomer).sort((a,b)=>a.first.date.localeCompare(b.first.date));nc.replaceChildren(...all.map(personButton));if(!all.length)nc.append(el("p","No new merged-PR authors in this edition."));
 showBoard("#merged-board",data.boards.merged);showBoard("#reviewed-board",data.boards.reviewed);
 $("#method-text").textContent=m.repositories.join(", ")+". "+c.review_definition+" "+c.newcomer_definition+" Release credits, when available, are based on the earliest stable release in the edition verified to contain an in-year merge.";
}
function showHistory(x){
 const d=el("details"),summary=el("summary",x.meta.year+" · "+fmt(x.community.contributors)+" active contributors · "+fmt(x.community.newcomers)+" newcomers");d.append(summary);
 const grid=el("div",undefined,"history-entry");
 for(const [label,rows] of [["Top code contributors",x.boards.merged],["Top review contributors",x.boards.reviewed],["New contributors",x.newcomers]]){
  const box=el("div");box.append(el("h4",label));const list=el("ol");for(const p of rows){const li=el("li"),a=el("a",p.name||p.login);a.href="https://github.com/"+encodeURIComponent(p.login);a.rel="noopener";li.append(a);if(p.count!==undefined)li.append(document.createTextNode(" · "+fmt(p.count)));list.append(li)}box.append(list);grid.append(box)
 }d.append(grid);$("#history-list").append(d)
}
async function load(){
 $("#unwrap").disabled=true;
 try{
  const response=await fetch("data/edition.json",{cache:"no-cache"});if(!response.ok)throw Error("edition unavailable");data=await response.json();
  if(!data.meta||!Array.isArray(data.people))throw Error("invalid edition");
  showEdition();$("#unwrap").disabled=false;status.textContent=data.meta.demo?"Demo edition — fictional contributors, not real KServe statistics.":"Enter your handle to find your personal story.";
  const params=new URLSearchParams(location.search);if(params.get("user"))lookup(params.get("user"),false);
 }catch(e){status.textContent="The yearbook data has not been published yet.";$("#numbers").textContent="No published edition yet.";console.error(e)}
 try{
  const res=await fetch("data/history/index.json");if(!res.ok)throw Error("history unavailable");const years=await res.json();
  for(const y of years){if(!/^\d{4}$/.test(String(y)))continue;const r=await fetch("data/history/"+y+".json");if(r.ok)showHistory(await r.json())}
 }catch(e){console.warn(e)}
 if(!$("#history-list").children.length)$("#history-list").textContent="The archive will grow with each annual edition.";
}
async function copy(s){try{await navigator.clipboard.writeText(s);shareStatus.textContent="Copied."}catch(e){shareStatus.textContent="Clipboard unavailable. Select and copy this text: "+s}}
$("#lookup").addEventListener("submit",e=>{e.preventDefault();lookup($("#handle").value)});
function resetShare(){
 shareSnapshot=null;$("#download").disabled=true;$("#native-share").hidden=true;$("#share-caption").value="";$("#share-caption").disabled=true;$("#copy-caption").disabled=true;
 $("#copy-png").disabled=true;$("#copy-post-links").disabled=true;$("#linkedin-share").disabled=true;
 $("#linkedin-open").hidden=true;$("#linkedin-open").removeAttribute("href");
}
function downloadPNG(snapshot){
 if(!snapshot)return false;
 const url=URL.createObjectURL(snapshot.blob),a=el("a");a.href=url;a.download=snapshot.name;
 document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);return true;
}
$("#download").addEventListener("click",()=>{if(downloadPNG(shareSnapshot))shareStatus.textContent="Your PNG download is ready."});
function updateShareLinks(){
 if(!shareSnapshot)return;
 const parts=YearbookShare.splitCaption($("#share-caption").value);
 $("#linkedin-open").href=YearbookShare.linkedinURL(parts.body);
 $("#copy-post-links").disabled=!parts.links;
}
async function copyImage(snapshot){
 await YearbookShare.copyPNG(snapshot.blob,navigator.clipboard,globalThis.ClipboardItem);
}
$("#copy-png").addEventListener("click",async()=>{
 const snapshot=shareSnapshot;if(!snapshot)return;
 try{await copyImage(snapshot);if(shareSnapshot===snapshot)shareStatus.textContent="PNG copied. Paste it into your LinkedIn post (Ctrl+V or Cmd+V)."}
 catch(e){if(shareSnapshot===snapshot)shareStatus.textContent="Image clipboard unavailable. Try device sharing or the optional Download PNG button."}
});
$("#linkedin-share").addEventListener("click",async()=>{
 const snapshot=shareSnapshot;if(!snapshot)return;
 const composer=YearbookShare.linkedinURL(YearbookShare.splitCaption($("#share-caption").value).body);
 $("#linkedin-share").disabled=true;
 try{
  await copyImage(snapshot);
  if(shareSnapshot!==snapshot)return;
  shareStatus.textContent="PNG copied. In LinkedIn, click the post editor and paste (Ctrl+V or Cmd+V). Add your links after the image. If the tab did not open, use Open LinkedIn below.";
 }catch(e){
  if(shareSnapshot!==snapshot)return;
  shareStatus.textContent="Could not copy the PNG. Try Copy PNG again, device sharing, or Download PNG as a fallback.";
 }
 if(shareSnapshot!==snapshot)return;
 $("#linkedin-share").disabled=false;
 $("#linkedin-open").hidden=false;
 window.open(composer,"_blank","noopener,noreferrer");
});
$("#copy-post-links").addEventListener("click",()=>{if(shareSnapshot)copy(YearbookShare.splitCaption($("#share-caption").value).links)});
$("#native-share").addEventListener("click",async()=>{
 const snapshot=shareSnapshot;if(!snapshot?.file)return;
 try{await navigator.share({files:[snapshot.file],title:"KServe Yearbook",text:$("#share-caption").value});}
 catch(e){if(e.name!=="AbortError")shareStatus.textContent="Device sharing is unavailable. Try Copy PNG or the optional download instead."}
});
$("#copy-link").addEventListener("click",()=>{if(selected)copy(YearbookShare.personalURL(location.href,selected.login))});
$("#share-caption").addEventListener("input",updateShareLinks);
$("#copy-caption").addEventListener("click",()=>{if(shareSnapshot)copy($("#share-caption").value)});
load();
})();
