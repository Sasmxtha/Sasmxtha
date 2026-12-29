(() => {
  "use strict";
  const canvas = document.querySelector("#visual");
  const ctx = canvas.getContext("2d");
  const scenes = [...document.querySelectorAll(".scene")];
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const TAU = Math.PI * 2, U = 96, V = 12;
  const colors = ["#83d7e5","#8bc7ff","#79ded1","#a8a8ff","#76d8bf","#91d5f3","#acb9ff","#83d7e5"];
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const smooth = x => x*x*(3-2*x);
  const add = (a,b) => a.map((x,i) => x+b[i]);
  const mul = (a,k) => a.map(x => x*k);
  const sub = (a,b) => a.map((x,i) => x-b[i]);
  const norm = a => mul(a,1/(Math.hypot(...a)||1));
  const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  function knot(u,v) {
    const center = t => [(1.65+.55*Math.cos(3*t))*Math.cos(2*t),
      (1.65+.55*Math.cos(3*t))*Math.sin(2*t), .55*Math.sin(3*t)];
    const tangent = norm(sub(center(u+.001),center(u-.001)));
    const n = norm(cross(tangent,[0,0,1])), b = norm(cross(tangent,n));
    return add(center(u),add(mul(n,.19*Math.cos(v)),mul(b,.19*Math.sin(v))));
  }
  function globe(u,v,mode) {
    const lat = (v/TAU-.5)*Math.PI;
    const r = 2.05 + (mode === 1 ? .12*Math.cos(5*u)*Math.cos(3*lat) : 0);
    return [r*Math.cos(lat)*Math.cos(u),r*Math.sin(lat),r*Math.cos(lat)*Math.sin(u)];
  }
  function surface(u,v,mode) {
    const x = (u/TAU-.5)*4.4, z = (v/TAU-.5)*3.5;
    const y = mode === 3 ? .65*Math.sin(2*x+z)*Math.cos(z*1.3) :
      mode === 5 ? .72*Math.exp(-.45*(x*x+z*z))*Math.cos(2*x) :
      .42*Math.cos(2.5*z)+.24*Math.sin(2*x-z);
    return [x,y,z];
  }
  function hand(u,v) {
    // A continuous curved surface with a palm and five rounded fingertips.
    const x=(u/TAU-.5)*2.6, along=v/TAU;
    const centers=[-1.04,-.52,0,.52,1.04], lengths=[.8,1.45,1.7,1.5,1.05];
    const tips=Math.max(...centers.map((c,i) =>
      lengths[i]*Math.exp(-Math.pow((x-c)/.20,4))));
    const y=-1.65+along*(1.7+tips);
    const z=.32*Math.cos(x*1.1)*Math.sin(along*Math.PI);
    return [x,y,z];
  }
  function shape(mode,i,j) {
    const openSurface=mode>=3 && mode<=6;
    const u = TAU*i/(openSurface ? U-1 : U);
    const v = TAU*j/((mode===0 || mode===7) ? V : V-1);
    if (mode === 0 || mode === 7) return knot(u,v);
    if (mode === 1 || mode === 2) return globe(u,v,mode);
    if (mode === 4) return hand(u,v);
    return surface(u,v,mode);
  }
  const meshes = scenes.map((_,m) =>
    Array.from({length:U},(_,i) => Array.from({length:V},(_,j) => shape(m,i,j))));
  let width=0,height=0,anchors=[],scroll=0,frame=0,last=0,dirty=true,paused=false;
  function resize() {
    width=window.innerWidth; height=window.innerHeight;
    const dpr=Math.min(window.devicePixelRatio||1,1.5);
    canvas.width=Math.round(width*dpr); canvas.height=Math.round(height*dpr);
    ctx.setTransform(dpr,0,0,dpr,0,0);
    anchors=scenes.map(el => el.offsetTop);
    dirty=true;
  }
  function position(m) {
    if (width <= 700) return [.5,m===0 ? .53 : .32,Math.min(width*.37,height*.19)];
    if (m===0) return [.5,.56,Math.min(width*.25,height*.20)];
    return [m%2 ? .75 : .25,.50,Math.min(width*.20,height*.29)];
  }
  function draw(time) {
    ctx.clearRect(0,0,width,height);
    let m=0;
    while (m<anchors.length-1 && scroll>=anchors[m+1]) m++;
    const n=Math.min(m+1,meshes.length-1);
    const progress=clamp((scroll-anchors[m])/(anchors[n]-anchors[m]||1),0,1);
    const t=(paused || reduced.matches) ? 0 : smooth(progress);
    const a=position(m), b=position(n);
    const cx=width*(a[0]+(b[0]-a[0])*t), cy=height*(a[1]+(b[1]-a[1])*t);
    const scale=(a[2]+(b[2]-a[2])*t)/2.5;
    const angle=(paused || reduced.matches) ? .35 : time*.00018;
    const tilt=.35+Math.sin(angle*.7)*.18;
    const ca=Math.cos(angle), sa=Math.sin(angle), ct=Math.cos(tilt), st=Math.sin(tilt);
    const projected=Array.from({length:U},(_,i) => Array.from({length:V},(_,j) => {
      const p=meshes[m][i][j], q=meshes[n][i][j];
      let x=p[0]+(q[0]-p[0])*t, y=p[1]+(q[1]-p[1])*t, z=p[2]+(q[2]-p[2])*t;
      const rx=x*ca-z*sa, rz=x*sa+z*ca;
      const ry=y*ct-rz*st, depth=y*st+rz*ct;
      const perspective=7/(7-depth);
      return [cx+rx*scale*perspective,cy+ry*scale*perspective,depth];
    }));
    ctx.lineWidth=.8; ctx.strokeStyle=colors[t<.5?m:n];
    ctx.globalAlpha=.47;
    for (let j=0;j<V;j++) {
      ctx.beginPath();
      for (let i=0;i<U;i++) {
        const p=projected[i][j];
        if (i===0) ctx.moveTo(p[0],p[1]); else ctx.lineTo(p[0],p[1]);
      }
      if ((m<=2 || m===7) && (n<=2 || n===7)) ctx.closePath();
      ctx.stroke();
    }
    ctx.globalAlpha=.29;
    for (let i=0;i<U;i+=3) {
      ctx.beginPath();
      for (let j=0;j<V;j++) {
        const p=projected[i][j];
        if (j===0) ctx.moveTo(p[0],p[1]); else ctx.lineTo(p[0],p[1]);
      }
      if ((m===0 || m===7) && (n===0 || n===7)) ctx.closePath();
      ctx.stroke();
    }
    ctx.fillStyle=colors[t<.5?m:n]; ctx.globalAlpha=.9;
    for (let i=0;i<U;i+=6) {
      const p=projected[i][Math.floor(V/2)];
      ctx.beginPath(); ctx.arc(p[0],p[1],1.4,0,TAU); ctx.fill();
    }
    ctx.globalAlpha=1;
  }
  function tick(time) {
    frame=0;
    if (document.hidden) return;
    if (dirty || (!paused && !reduced.matches && time-last>25)) {
      draw(time); last=time; dirty=false;
    }
    if (!paused && !reduced.matches) frame=requestAnimationFrame(tick);
  }
  function request() { dirty=true; if (!frame && !document.hidden) frame=requestAnimationFrame(tick); }
  window.addEventListener("resize",() => { resize(); request(); },{passive:true});
  window.addEventListener("scroll",() => { scroll=window.scrollY; request(); },{passive:true});
  document.addEventListener("visibilitychange",() => { if (!document.hidden) request(); });
  reduced.addEventListener("change",request);
  const toggle=document.querySelector("#motion-toggle");
  toggle.addEventListener("click",() => {
    paused=!paused;
    document.documentElement.classList.toggle("motion-paused",paused);
    toggle.setAttribute("aria-pressed",String(paused));
    toggle.setAttribute("aria-label",paused ? "Resume animation" : "Pause animation");
    toggle.title=paused ? "Resume animation" : "Pause animation";
    toggle.textContent=paused ? "▶" : "Ⅱ";
    request();
  });
  document.documentElement.classList.add("js");
  if ("IntersectionObserver" in window) {
    const observer=new IntersectionObserver(entries => entries.forEach(e => {
      if (e.isIntersecting) e.target.classList.add("visible");
    }),{threshold:.25});
    scenes.forEach(el => observer.observe(el));
  } else scenes.forEach(el => el.classList.add("visible"));
  const dialog=document.querySelector("#reel"), video=document.querySelector("#reel-video");
  document.querySelector("#reel-open").addEventListener("click",() => {
    dialog.showModal(); video.play().catch(() => {});
  });
  document.querySelector("#reel-close").addEventListener("click",() => dialog.close());
  dialog.addEventListener("close",() => { video.pause(); video.currentTime=0; });
  scroll=window.scrollY; resize(); request();
})();
