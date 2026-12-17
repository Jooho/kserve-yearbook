/* Pure helpers for static, consent-based sharing. No OAuth or third-party SDK. */
(() => {
"use strict";
function linkedinURL(personalURL){
 const endpoint=new URL("https://www.linkedin.com/sharing/share-offsite/");
 endpoint.searchParams.set("url",personalURL);
 return endpoint.href;
}
function filename(year,login){return "kserve-"+year+"-"+login+".png"}
function caption(meta,person,personalURL){
 const achievements=(person.badges||[]).slice(0,3).join(", ");
 return (meta.demo?"Demo card (fictional data) — ":"")+"My "+meta.year+" in KServe"+(achievements?": "+achievements:"")+". Grateful to be part of the open inference community!\n\n"+personalURL+"\n\n#KServeWrapped"+meta.year+" #KServe #OpenSource\nhttps://kserve.github.io/website/";
}
window.YearbookShare={linkedinURL,filename,caption};
})();
