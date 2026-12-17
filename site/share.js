/* Pure helpers for static, consent-based sharing. No OAuth or third-party SDK. */
(() => {
"use strict";
function personalURL(pageURL,login){
 const url=new URL(pageURL);
 const handle=login??url.searchParams.get("user");
 url.search="";url.hash="";
 if(handle)url.searchParams.set("user",handle);
 return url.href;
}
function linkedinURL(message){
 // Open the normal composer, not LinkedIn's link-only sharing dialog.
 // Text prefill is best effort; the app copies the PNG instead.
 const endpoint=new URL("https://www.linkedin.com/feed/");
 endpoint.searchParams.set("shareActive","true");
 if(message)endpoint.searchParams.set("text",message);
 return endpoint.href;
}
// Keep external URLs out of the initial image-post composer: LinkedIn would
// otherwise create an article preview before the user can paste their PNG.
function splitCaption(message){
 const lines=String(message||"").split(/\r?\n/),links=[],body=[];
 for(const line of lines)(/https?:\/\//i.test(line)?links:body).push(line);
 return {body:body.join("\n").replace(/\n{3,}/g,"\n\n").trim(),links:links.join("\n").trim()};
}
async function copyPNG(blob,clipboard,Item){
 if(!blob||blob.type!=="image/png"||!clipboard?.write||typeof Item!=="function")throw new Error("PNG clipboard unavailable");
 await clipboard.write([new Item({"image/png":blob})]);
}
function filename(year,login){return "kserve-"+year+"-"+login+".png"}
function caption(meta,person,link,mode){
 const s=person.stats||{},actions=[];
 if(s.merged>0)actions.push("contribute changes");
 else if(s.opened>0)actions.push("propose changes");
 if(s.reviewed>0)actions.push("review others’ work");
 if(s.issues>0)actions.push("report issues");
 const activity=actions.length===1?actions[0]:actions.length===2?actions.join(" and "):actions.slice(0,-1).join(", ")+", and "+actions[actions.length-1];
 const opening=person.newcomer
  ? "🌱 "+meta.year+" was a new milestone in my open source journey. I'm excited to be part of the KServe community!"
  : mode==="impact"
    ? "I'm proud to have contributed to KServe in "+meta.year+" and to be part of a community shaping the future of open AI inference."
    : "I'm grateful to have been part of the KServe community in "+meta.year+", contributing to open AI inference on Kubernetes.";
 const lines=[opening];
 if(actions.length)lines.push("Along the way, I had the opportunity to "+activity+".");
 lines.push("Thank you to everyone in the community who shared their knowledge and time. Here’s to another year of building in the open!");
 lines.push("My KServe Yearbook: "+personalURL(link,person.login)+"\nLearn more about KServe, a CNCF project: https://www.cncf.io/projects/kserve/");
 lines.push("#KServe #KServeWrapped"+meta.year+" #OpenSource #CNCF #Kubernetes #AIInference");
 if(meta.demo)lines.unshift("Demo card — fictional data.");
 return lines.join("\n\n");
}
window.YearbookShare={personalURL,linkedinURL,splitCaption,copyPNG,filename,caption};
})();
