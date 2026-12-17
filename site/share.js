/* Pure helpers for static, consent-based sharing. No OAuth or third-party SDK. */
(() => {
"use strict";
function linkedinURL(personalURL){
 const endpoint=new URL("https://www.linkedin.com/sharing/share-offsite/");
 endpoint.searchParams.set("url",personalURL);
 return endpoint.href;
}
function filename(year,login){return "kserve-"+year+"-"+login+".png"}
function caption(meta,person,personalURL,mode){
 const achievements=(person.badges||[]).slice(0,3).join(" · ");
 const s=person.stats||{},fmt=n=>new Intl.NumberFormat("en-US").format(n);
 const metrics=[];
 if(s.merged>0)metrics.push(fmt(s.merged)+" merged PR"+(s.merged===1?"":"s"));
 if(s.reviewed>0)metrics.push(fmt(s.reviewed)+" reviewed PR"+(s.reviewed===1?"":"s"));
 if(s.collaborators>0)metrics.push(fmt(s.collaborators)+" collaborator"+(s.collaborators===1?"":"s"));
 if(!metrics.length&&s.issues>0)metrics.push(fmt(s.issues)+" issue"+(s.issues===1?"":"s")+" opened");
 if(!metrics.length&&s.opened>0)metrics.push(fmt(s.opened)+" PR"+(s.opened===1?"":"s")+" opened");
 const opening=person.newcomer
  ? "🌱 "+meta.year+" marks my first merged PR in KServe! I'm excited to be part of this open source community."
  : mode==="impact"
    ? "🎉 Proud to look back on my "+meta.year+" contributions to KServe and the open inference community."
    : "💙 Grateful to have been part of KServe in "+meta.year+". Every contribution helps build open inference together.";
 const lines=[opening];
 if(metrics.length)lines.push("My year: "+metrics.join(" · ")+".");
 if(achievements)lines.push("Yearbook achievements: "+achievements+".");
 lines.push("Thank you to everyone who shared reviews, ideas, and their time. Looking forward to building together next year!");
 lines.push("Discover your own KServe Yearbook: "+personalURL);
 lines.push("Learn more about KServe: https://kserve.github.io/website/");
 lines.push("#KServe #KServeWrapped"+meta.year+" #OpenSource #CNCF #Kubernetes #AIInference");
 if(meta.demo)lines.unshift("Demo card — fictional data.");
 return lines.join("\n\n");
}
window.YearbookShare={linkedinURL,filename,caption};
})();
