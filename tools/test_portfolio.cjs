// Exercise the scene renderer without a browser or external dependencies.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const source = fs.readFileSync(path.join(__dirname,"../docs/app.js"),"utf8");

function test(width,height,reduced) {
  let draws=0, queue=[], events={}, clicks={};
  const finite=(...args) => assert(args.every(Number.isFinite),"Non-finite canvas coordinate");
  const ctx={
    setTransform:finite, clearRect:finite, beginPath(){}, closePath(){},
    moveTo:finite, lineTo:finite, arc:finite, fill(){}, stroke(){ draws++; }
  };
  const scenes=Array.from({length:8},(_,i) => ({
    offsetTop:i*height, classList:{add(){}}
  }));
  const canvas={getContext:() => ctx};
  const toggle={addEventListener:(name,fn) => {clicks.toggle=fn;},setAttribute(){}};
  const dialog={showModal(){this.open=true;},close(){this.open=false; clicks.close?.();},
    addEventListener:(name,fn) => {clicks.close=fn;}};
  const video={play:() => Promise.resolve(),pause(){}};
  const open={addEventListener:(name,fn) => {clicks.open=fn;}};
  const close={addEventListener:(name,fn) => {clicks.closeButton=fn;}};
  const elements={"#visual":canvas,"#motion-toggle":toggle,"#reel":dialog,
    "#reel-video":video,"#reel-open":open,"#reel-close":close};
  const document={hidden:false,documentElement:{classList:{add(){},toggle(){}}},
    querySelector:s => elements[s],querySelectorAll:() => scenes,addEventListener(){}};
  const window={innerWidth:width,innerHeight:height,devicePixelRatio:1,scrollY:0,
    matchMedia:() => ({matches:reduced,addEventListener(){}}),
    addEventListener:(name,fn) => {events[name]=fn;}};
  const sandbox={document,window,requestAnimationFrame:fn => {queue.push(fn);return queue.length;}};
  vm.runInNewContext(source,sandbox);
  const tick=t => {const fn=queue.shift(); assert(fn,"Missing frame"); fn(t);};
  tick(0);
  for(let i=0;i<8;i++) {
    window.scrollY=i*height; events.scroll(); tick((i+1)*50);
    window.scrollY=i*height+height*.5; events.scroll(); tick((i+1)*50+25);
  }
  clicks.toggle(); tick(500);
  clicks.open(); assert(dialog.open);
  clicks.closeButton(); assert(!dialog.open);
  assert(draws>0);
}
test(1440,900,false);
test(390,844,false);
test(1280,720,true);
console.log("Portfolio scene tests passed.");
