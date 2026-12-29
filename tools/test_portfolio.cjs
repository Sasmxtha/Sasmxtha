// Test scene rendering, project selection and reduced motion without dependencies.
const fs=require("node:fs"), path=require("node:path"), vm=require("node:vm");
const assert=require("node:assert/strict");
const source=fs.readFileSync(path.join(__dirname,"../docs/app.js"),"utf8");
function test(width,height,reduced) {
  let queue=[], events={}, scroll=0, strokes=0;
  const finite=(...xs)=>assert(xs.every(Number.isFinite),"Invalid canvas coordinate");
  const ctx={setTransform:finite,clearRect:finite,beginPath(){},closePath(){},
    moveTo:finite,lineTo:finite,stroke(){strokes++;}};
  const element=()=>({attrs:{},events:{},setAttribute(k,v){this.attrs[k]=v;},
    removeAttribute(k){delete this.attrs[k];},addEventListener(k,f){this.events[k]=f;},
    focus(){},textContent:""});
  const tabs=Array.from({length:4},(_,i)=>({...element(),id:"tab-"+i}));
  const stage=(top,left,w,h)=>({getBoundingClientRect:()=>({top:top-scroll,left,width:w,height:h})});
  const els={"#visual":{getContext:()=>ctx},"#hero-stage":stage(height*.3,width*.25,width*.5,height*.34),
    "#work-stage":stage(height*1.3,width*.5,width*.4,height*.4),
    "#project-panel":element(),"#project-title":element(),"#project-category":element(),
    "#project-description":element(),"#project-link":element(),"#motion-toggle":element(),
    "#reel":{...element(),showModal(){this.open=true;},close(){this.open=false;this.events.close();}},
    "#reel-video":{play:()=>Promise.resolve(),pause(){}},
    "#reel-open":element(),"#reel-close":element()};
  const document={hidden:false,documentElement:{classList:{toggle(){}}},
    querySelector:s=>els[s],querySelectorAll:()=>tabs,addEventListener(){}};
  const window={innerWidth:width,innerHeight:height,devicePixelRatio:1,
    get scrollY(){return scroll;},matchMedia:()=>({matches:reduced,addEventListener(){}}),
    addEventListener:(k,f)=>{events[k]=f;}};
  vm.runInNewContext(source,{document,window,performance:{now:()=>1000},
    requestAnimationFrame:f=>{queue.push(f);return queue.length;}});
  const tick=t=>{const f=queue.shift();assert(f,"Missing frame");f(t);};
  tick(0);
  scroll=height; events.scroll(); tick(50);
  for(let i=0;i<4;i++) {
    tabs[i].events.click(); tick(1100+i*50);
    assert.equal(tabs[i].attrs["aria-selected"],"true");
    assert(els["#project-title"].textContent);
  }
  tabs[3].events.keydown({key:"Home",preventDefault(){}});
  tick(1500); assert.equal(els["#project-title"].textContent,"GTN · Dime Scan");
  assert.equal(els["#project-link"].hidden,true);
  els["#motion-toggle"].events.click(); tick(1600);
  els["#reel-open"].events.click(); assert(els["#reel"].open);
  els["#reel-close"].events.click(); assert(!els["#reel"].open);
  assert(strokes>0);
}
test(1440,900,false); test(390,844,false); test(1280,720,true);
console.log("Portfolio scene tests passed.");
