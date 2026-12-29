(() => {
  "use strict";
  const canvas=document.querySelector("#visual"), ctx=canvas.getContext("2d");
  const hero=document.querySelector("#hero-stage"), work=document.querySelector("#work-stage");
  const tabs=[...document.querySelectorAll("[data-project]")];
  const panel=document.querySelector("#project-panel");
  const projects=[
    {title:"GTN · Dime Scan",category:"Computer vision / Engineering",
      description:"An AI-assisted workflow for digitizing dimensions from engineering drawings, reviewing detections and exporting inspection reports."},
    {title:"Beam Elasticity PINN",category:"Scientific machine learning",
      description:"Physics-informed neural networks for beam, plate and solid mechanics, with results compared against ANSYS Mechanical.",
      link:"https://github.com/Sasmxtha/beam-elasticity-pinn"},
    {title:"Hand Exo",category:"Robotics / Rehabilitation",
      description:"A gesture-controlled rehabilitation game combining a robotic glove with movement analytics.",
      link:"https://github.com/Sasmxtha/hand_exo"},
    {title:"EVA",category:"Desktop software / Interaction",
      description:"A Windows desktop companion with focus timers, voice commands and timestamped Word notes.",
      link:"https://github.com/Sasmxtha/EVA"}
  ];
  const reduced=window.matchMedia("(prefers-reduced-motion: reduce)");
  const TAU=2*Math.PI, U=96, V=14;
  const colors=["#83d7e5","#8bc7ff","#a8a8ff","#76d8bf","#83d7e5"];
  const clamp=(x,a,b) => Math.max(a,Math.min(b,x));
  const ease=x => x*x*(3-2*x);
  const mix=(a,b,t) => a+(b-a)*t;
  const add=(a,b) => a.map((x,i)=>x+b[i]);
  const sub=(a,b) => a.map((x,i)=>x-b[i]);
  const mul=(a,k) => a.map(x=>x*k);
  const norm=a => mul(a,1/(Math.hypot(...a)||1));
  const cross=(a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  function knot(u,v) {
    const center=t => [(1.65+.55*Math.cos(3*t))*Math.cos(2*t),
      (1.65+.55*Math.cos(3*t))*Math.sin(2*t),.55*Math.sin(3*t)];
    const tangent=norm(sub(center(u+.001),center(u-.001)));
    const n=norm(cross(tangent,[0,0,1])), b=norm(cross(tangent,n));
    return add(center(u),add(mul(n,.19*Math.cos(v)),mul(b,.19*Math.sin(v))));
  }
  function shape(mode,i,j) {
    const u=TAU*i/((mode===2 || mode===3) ? U-1 : U);
    const v=TAU*j/((mode===2 || mode===3) ? V-1 : V);
    if (mode===0) return knot(u,v);
    if (mode===1) {
      // A rounded rectangular engineering component with an inset.
      const s=x => Math.sign(x)*Math.pow(Math.abs(x),.32);
      const r=1.35+.65*s(Math.cos(v));
      return [r*s(Math.cos(u)),.74*r*s(Math.sin(u)),.28*s(Math.sin(v))];
    }
    if (mode===2) {
      const x=(u/TAU-.5)*4.4, z=(v/TAU-.5)*3.5;
      return [x,.7*Math.exp(-.38*(x*x+z*z))*Math.cos(2*x),z];
    }
    if (mode===3) {
      const x=(u/TAU-.5)*2.6, a=v/TAU;
      const tips=Math.max(...[-1.04,-.52,0,.52,1.04].map((c,k)=>
        [.8,1.45,1.7,1.5,1.05][k]*Math.exp(-Math.pow((x-c)/.20,4))));
      return [x,-1.65+a*(1.7+tips),.32*Math.cos(x*1.1)*Math.sin(a*Math.PI)];
    }
    const lat=(v/TAU-.5)*Math.PI, r=2.05;
    return [r*Math.cos(lat)*Math.cos(u),r*Math.sin(lat),r*Math.cos(lat)*Math.sin(u)];
  }
  const meshes=Array.from({length:5},(_,m)=>
    Array.from({length:U},(_,i)=>Array.from({length:V},(_,j)=>shape(m,i,j))));
  let width=0,height=0,frame=0,last=0,dirty=true,paused=false;
  let selected=0,previous=0,changed=0;
  function resize() {
    width=window.innerWidth; height=window.innerHeight;
    const dpr=Math.min(window.devicePixelRatio||1,1.5);
    canvas.width=Math.round(width*dpr); canvas.height=Math.round(height*dpr);
    ctx.setTransform(dpr,0,0,dpr,0,0); dirty=true;
  }
  function center(el) {
    const r=el.getBoundingClientRect();
    return [r.left+r.width/2,r.top+r.height/2,Math.min(r.width*.42,r.height*.43)];
  }
  function draw(time) {
    ctx.clearRect(0,0,width,height);
    const a=center(hero), b=center(work);
    const start=window.innerHeight*.15;
    const distance=Math.max(1,work.getBoundingClientRect().top+window.scrollY-start);
    const motion=!(paused || reduced.matches);
    const progress=clamp((window.scrollY-start)/distance,0,1);
    const t=motion ? ease(progress) : (progress>=.5 ? 1 : 0);
    const cx=mix(a[0],b[0],t), cy=mix(a[1],b[1],t), size=mix(a[2],b[2],t);
    const fade=clamp((height+size-cy)/(size||1),0,1)*clamp((cy+size)/(size||1),0,1);
    if (!fade || !size) return;
    const blend=motion ? ease(clamp((time-changed)/750,0,1)) : 1;
    const angle=motion ? time*.00015 : .35;
    const ca=Math.cos(angle),sa=Math.sin(angle),ct=Math.cos(.35),st=Math.sin(.35);
    const points=Array.from({length:U},(_,i)=>Array.from({length:V},(_,j)=>{
      const p=meshes[0][i][j], q=meshes[previous+1][i][j], r=meshes[selected+1][i][j];
      const v=q.map((x,k)=>mix(x,r[k],blend));
      const [x,y,z]=p.map((x,k)=>mix(x,v[k],t));
      const rx=x*ca-z*sa, rz=x*sa+z*ca;
      const ry=y*ct-rz*st, depth=y*st+rz*ct;
      const scale=size/2.35*7/(7-depth);
      return [cx+rx*scale,cy+ry*scale];
    }));
    ctx.strokeStyle=colors[t<.5?0:selected+1]; ctx.lineWidth=.85;
    ctx.globalAlpha=.55*fade;
    const closedRow=t<.05 || selected===0 || selected===3;
    const closedCol=t<.05 || (blend>.99 && selected===0);
    for (let j=0;j<V;j++) {
      ctx.beginPath();
      for (let i=0;i<U;i++) {
        const p=points[i][j];
        if (!i) ctx.moveTo(...p); else ctx.lineTo(...p);
      }
      if (closedRow) ctx.closePath();
      ctx.stroke();
    }
    ctx.globalAlpha=.32*fade;
    for (let i=0;i<U;i+=3) {
      ctx.beginPath();
      for (let j=0;j<V;j++) {
        const p=points[i][j];
        if (!j) ctx.moveTo(...p); else ctx.lineTo(...p);
      }
      if (closedCol) ctx.closePath();
      ctx.stroke();
    }
    ctx.globalAlpha=1;
  }
  function tick(time) {
    frame=0;
    if (document.hidden) return;
    if (dirty || (!(paused || reduced.matches) && time-last>25)) {
      draw(time); last=time; dirty=false;
    }
    if (!(paused || reduced.matches)) frame=requestAnimationFrame(tick);
  }
  function request() { dirty=true; if (!frame && !document.hidden) frame=requestAnimationFrame(tick); }
  function select(index,focus=false) {
    if (index!==selected) {
      previous=selected; selected=index; changed=performance.now();
    }
    tabs.forEach((tab,i)=>{
      tab.setAttribute("aria-selected",String(i===index));
      tab.tabIndex=i===index ? 0 : -1;
    });
    const p=projects[index];
    document.querySelector("#project-title").textContent=p.title;
    document.querySelector("#project-category").textContent=p.category;
    document.querySelector("#project-description").textContent=p.description;
    const link=document.querySelector("#project-link");
    link.hidden=!p.link;
    if (p.link) link.href=p.link; else link.removeAttribute("href");
    panel.setAttribute("aria-labelledby",tabs[index].id);
    if (!(paused || reduced.matches) && panel.animate)
      panel.animate([{opacity:.45,transform:"translateY(5px)"},{opacity:1,transform:"none"}],{duration:320,easing:"ease-out"});
    if (focus) tabs[index].focus();
    request();
  }
  tabs.forEach((tab,i)=>{
    tab.addEventListener("click",()=>select(i));
    tab.addEventListener("keydown",e=>{
      let n;
      if (e.key==="ArrowRight") n=(i+1)%tabs.length;
      if (e.key==="ArrowLeft") n=(i+tabs.length-1)%tabs.length;
      if (e.key==="Home") n=0;
      if (e.key==="End") n=tabs.length-1;
      if (n!==undefined) { e.preventDefault(); select(n,true); }
    });
  });
  const toggle=document.querySelector("#motion-toggle");
  toggle.addEventListener("click",()=>{
    paused=!paused; document.documentElement.classList.toggle("motion-paused",paused);
    toggle.setAttribute("aria-pressed",String(paused));
    toggle.setAttribute("aria-label",paused?"Resume animation":"Pause animation");
    toggle.title=paused?"Resume animation":"Pause animation";
    toggle.textContent=paused?"▶":"Ⅱ"; request();
  });
  const dialog=document.querySelector("#reel"), video=document.querySelector("#reel-video");
  document.querySelector("#reel-open").addEventListener("click",()=>{
    dialog.showModal(); video.play().catch(()=>{});
  });
  document.querySelector("#reel-close").addEventListener("click",()=>dialog.close());
  dialog.addEventListener("close",()=>{video.pause();video.currentTime=0;});
  window.addEventListener("resize",()=>{resize();request();},{passive:true});
  window.addEventListener("scroll",request,{passive:true});
  document.addEventListener("visibilitychange",()=>{if (!document.hidden) request();});
  reduced.addEventListener("change",request);
  resize(); request();
})();
