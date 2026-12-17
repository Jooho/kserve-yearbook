(() => {
"use strict";
const $=s=>document.querySelector(s), el=(tag,content,cls)=>{const x=document.createElement(tag);if(content!==undefined)x.textContent=content;if(cls)x.className=cls;return x};
let data,selected,mode="journey",renderCounter=0;
const status=$("#lookup-status"),shareStatus=$("#share-status"),fmt=n=>new Intl.NumberFormat("en-US").format(n||0);
const handle=s=>String(s||"").trim().replace(/^@/,"").toLowerCase();
function valid(s){return /^[a-z\d](?:[a-z\d-]{0,37}[a-z\d])?$/i.test(s)}
function lookup(login,scroll=true){
 const normalized=handle(login);if(!valid(normalized)){status.textContent="Enter a valid GitHub handle.";return}
 const r=data?.people.find(p=>handle(p.login)===normalized);
 if(!r){selected=null;renderCounter++;$("#result").hidden=true;status.textContent="No matching contributor in this edition. Check your handle or the dates covered.";return}
 selected=r;$("#handle").value=r.login;status.textContent="Your year is ready.";$("#result").hidden=false;
 $("#result-title").textContent=r.name||r.login;
 $("#result-summary").textContent="@"+r.login+" · "+(r.newcomer?"First merged PR in "+data.meta.year:"KServe contributor");
 const rules=new Map((data.achievement_rules||[]).map(v=>[v.name,v]));
 const b=$("#badge-list");b.replaceChildren(...r.badges.map(v=>{const rule=rules.get(v),badge=el("span",(rule?.icon?rule.icon+" ":"")+v);if(rule)badge.title=rule.rule;return badge}));
 setURL();render();if(scroll)$("#result").scrollIntoView({behavior:"smooth",block:"start"});
}
function setURL(){if(!selected)return;const url=new URL(location.href);url.searchParams.set("user",selected.login);url.searchParams.set("view",mode);url.hash="";history.replaceState(null,"",url)}
async function render(){
 if(!selected)return;
 const serial=++renderCounter;$("#download").disabled=true;shareStatus.textContent="";
 $("#journey").setAttribute("aria-pressed",String(mode==="journey"));$("#impact").setAttribute("aria-pressed",String(mode==="impact"));
 const s=selected;try{
  const ok=await YearbookPoster.draw($("#poster"),s,data.meta,mode,data.community,()=>serial===renderCounter,data.people,undefined,data.achievement_rules);
  if(ok){$("#download").disabled=false;$("#poster").setAttribute("aria-label",s.name+" "+mode+" poster: "+s.stats.merged+" merged PRs and "+s.stats.reviewed+" reviewed PRs.");}
 }catch(e){shareStatus.textContent="Could not render the card. Please try again.";console.error(e)}
}
function switchMode(m){mode=m;setURL();render()}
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
  const params=new URLSearchParams(location.search);if(params.get("view")==="impact")mode="impact";if(params.get("user"))lookup(params.get("user"),false);
 }catch(e){status.textContent="The yearbook data has not been published yet.";$("#numbers").textContent="No published edition yet.";console.error(e)}
 try{
  const res=await fetch("data/history/index.json");if(!res.ok)throw Error("history unavailable");const years=await res.json();
  for(const y of years){if(!/^\d{4}$/.test(String(y)))continue;const r=await fetch("data/history/"+y+".json");if(r.ok)showHistory(await r.json())}
 }catch(e){console.warn(e)}
 if(!$("#history-list").children.length)$("#history-list").textContent="The archive will grow with each annual edition.";
}
async function copy(s){try{await navigator.clipboard.writeText(s);shareStatus.textContent="Copied."}catch(e){shareStatus.textContent="Clipboard unavailable. Select and copy this text: "+s}}
$("#lookup").addEventListener("submit",e=>{e.preventDefault();lookup($("#handle").value)});
$("#journey").addEventListener("click",()=>switchMode("journey"));$("#impact").addEventListener("click",()=>switchMode("impact"));
$("#download").addEventListener("click",()=>{if(!selected)return;const name="kserve-"+data.meta.year+"-"+selected.login+"-"+mode+".png";$("#poster").toBlob(blob=>{if(!blob){shareStatus.textContent="PNG generation failed. Please try again.";return}const a=el("a");a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);shareStatus.textContent="Your PNG is ready."},"image/png")});
$("#copy-link").addEventListener("click",()=>copy(location.href));
$("#copy-caption").addEventListener("click",()=>{if(!selected)return;copy("My "+data.meta.year+" in KServe: "+selected.badges.slice(0,3).join(", ")+". Grateful to be part of the open inference community!\n\n"+location.href+"\n\n#KServeWrapped"+data.meta.year+" #KServe #OpenSource")});
load();
})();
