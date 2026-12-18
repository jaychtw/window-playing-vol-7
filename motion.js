'use strict';
const controls={
 torso:[['twist','Twist','轉身',-45,45],['lean','Lean','前傾',-18,45],['tilt','Side tilt','側傾',-20,20]],
 hatch:[['hatch','Open hatch','艙蓋',0,100],['pilot','Pilot head','駕駛頭部',-45,45]],
 arm:[['arm','Raise','前舉',-40,130],['spread','Lift outward','側舉',-12,95],['swing','Swing','擺動',-45,45]],
 bend:[['bend','Bend','彎曲',0,102],['roll','Rotate','旋轉',-80,80],['guard','Slide guard','護甲滑動',0,100]],
 wrist:[['wrist','Flex','屈伸',-92,65],['turn','Turn','旋轉',-100,100],['fist','Clench','握拳',0,100],['palm','Open palm','展掌',0,100]],
 hip:[['hip','Raise','前抬',-30,82],['wide','Spread','側抬',-7,44],['yaw','Turn','旋轉',-30,42]],
 knee:[['knee','Bend','彎曲',0,100]],
 foot:[['ankle','Ankle','腳踝',-50,42],['foot','Turn','旋轉',-32,35],['toe','Toe','腳尖',-42,25]]
};
const neutral={jump:0};
for(const [group,rows] of Object.entries(controls))for(let [key] of rows)for(let a of (['torso','hatch'].includes(group)?['']:axes))neutral[key+a]=0;
const mirror=values=>Object.fromEntries(Object.entries(values).flatMap(([k,v])=>axes.map(s=>[k+s,v])));
const stance={...mirror({arm:8,spread:6,bend:34,fist:89,hip:18,knee:29,ankle:-11,wide:6,turn:12}),lean:10,twist:10,armR:21,bendR:52,hipL:27,kneeL:34,ankleL:-7};
const block={...stance,armR:32,armL:25,bendR:76,bendL:70,twist:-7,swingR:-11,swingL:-8};
const jab={...block,armL:84,bendL:4,swingL:-12,twist:-21,turnL:53,lean:13,bendR:58,armR:-6};
const cross={...block,armR:83,bendR:6,swingR:-11,twist:26,turnR:67,lean:15,armL:0,bendL:53};
const wind={...block,armR:-29,bendR:44,twist:-24,lean:16,kneeR:48,hipR:28,ankleR:-20};
const upper={...block,armR:78,bendR:34,twist:17,lean:-8,hipL:11,kneeL:19,turnR:-28,armL:-6,bendL:44};
const land={...mirror({fist:100}),lean:42,twist:15,tilt:12,hipL:79,kneeL:85,wideL:24,yawL:15,ankleL:-8,hipR:25,kneeR:97,wideR:6,ankleR:-50,toeR:-22,armR:-25,spreadR:4,swingR:-4,armL:-32,bendL:29,spreadL:37};
const flying={...mirror({fist:100,guard:35}),jump:.5,lean:24,armR:93,bendR:15,spreadL:26,hipL:62,kneeL:62,kneeR:40,twist:11};
const blast={...stance,lean:0,twist:4,armR:82,swingR:6,bendR:2,palmR:100,wristR:-86,turnR:0,guardR:100,fistR:0,armL:-17,bendL:44};
const charge={...blast,armR:32,bendR:53,twist:-12,lean:-5,guardR:60,palmR:40,wristR:-35,fistR:32};
const smash={...mirror({fist:100,spread:5,arm:-10,bend:0,hip:58,knee:90,ankle:-32,wide:18,swing:-14}),lean:45};
const hammer={...mirror({arm:127,bend:12,spread:4,fist:100,swing:-22,wide:6}),lean:-8};
const moves=[
 ['Battle stance','戰鬥架勢',stance,[[.32,{...stance,lean:14,armR:-8}],[.42,stance],[1.25,stance]]],
 ['Boxing combo','連環拳',jab,[[.38,block],[.18,jab],[.22,block],[.2,cross],[.26,block],[.32,wind],[.22,upper],[.3,upper],[.46,block]]],
 ['Hero landing','英雄落地',land,[[.25,{...stance,lean:25}],[.42,flying],[.14,flying],[.26,land],[.95,land],[.64,stance]]],
 ['Repulsor','掌心砲',blast,[[.5,charge],[.22,blast],[.35,blast],[.16,{...blast,bendR:14,lean:-8}],[.22,blast],[.49,blast],[.5,stance]]],
 ['Hulk smash','重擊',hammer,[[.32,stance],[.6,hammer],[.16,hammer],[.29,smash],[.67,smash],[.55,stance]]],
 ['Open cockpit','開啟駕駛艙',{hatch:100},[[.4,{}],[1.22,{hatch:100}],[.55,{hatch:100,pilot:-20}],[.55,{hatch:100,pilot:12}],[.42,{hatch:100}]]]
];
let pose={...neutral},movie=null,loop=false,frozen=false,audioCtx,muted=true;
function sound(low=90,high=40,seconds=.22,gain=.08){
 if(muted||!window.AudioContext)return;
 const ctx=audioCtx??=new AudioContext();if(ctx.state==='suspended')ctx.resume();
 const o=ctx.createOscillator(),g=ctx.createGain(),t=ctx.currentTime;
 o.type='triangle';o.frequency.setValueAtTime(low,t);o.frequency.exponentialRampToValueAtTime(high,t+seconds);
 g.gain.setValueAtTime(.001,t);g.gain.exponentialRampToValueAtTime(gain,t+.009);g.gain.exponentialRampToValueAtTime(.0001,t+seconds);
 o.connect(g);g.connect(ctx.destination);o.start();o.stop(t+seconds)
}
function stop(){
 movie=null;frozen=false;flash.visible=false;syncMovie()
}
function start(id){
 stop();
 const closing=id===5&&pose.hatch>95;
 const frames=closing?[[1.25,{}]]:id===-1?[[.48,{}]]:moves[id][3].slice();
 if(pose.hatch>1&&id!==5&&id!==-1)frames.unshift([.72,{}]);
 movie={id,frames,total:frames.reduce((v,f)=>v+f[0],0),initial:{...pose},t:0,prev:performance.now(),event:-1};
 sound(75,210,.36);syncMovie();drawSoon()
}
function blendPose(a,b,k){
 for(let key in neutral)pose[key]=(a[key]||0)*(1-k)+(b[key]||0)*k
}
function step(now){
 if(!movie||frozen)return;
 const m=movie;
 m.t+=Math.min(.09,Math.max(0,(now-m.prev)/1000));m.prev=now;
 if(m.t>=m.total){
  Object.assign(pose,neutral,m.frames.at(-1)[1]);apply(pose);
  if(loop&&m.id>=0){if(m.id===0&&m.frames.at(-1)[1]===stance){m.initial={...pose};m.frames=[[.6,{}],[.45,{}]];m.total=1.05;m.t=0;m.event=-1;return}start(m.id);return}stop();syncValues();return;
 }
 let time=m.t,i=0;
 while(time>m.frames[i][0])time-=m.frames[i++][0];
 const [span,end]=m.frames[i],f=time/span;
 blendPose(i?m.frames[i-1][1]:m.initial,end,smooth(f));apply(pose);
 if(m.event!==i){
  m.event=i;
  if([jab,cross,upper,blast].includes(end))sound(180,30,.24,.23);
  else if([smash,land].includes(end)&&span>.5)sound(100,22,.5,.42);
  else if(end.hatch)sound(370,165,.55,.05);
 }
 flash.visible=end===blast&&span>.28&&lights.palms&&lights.power>0;
 if(flash.visible){flash.scale.setScalar((.45+1.3*Math.sin(Math.PI*f))*lights.power/100)}
 $('#bar').style.transform='scaleX('+m.t/m.total+')';syncValues()
}
const flash=new T.Sprite(new T.SpriteMaterial({map:haze,depthWrite:false,blending:T.AdditiveBlending,transparent:true}));
flash.visible=false;
function freeze(){
 if(!movie)return;
 frozen=!frozen;movie.prev=performance.now();syncMovie();drawSoon()
}
