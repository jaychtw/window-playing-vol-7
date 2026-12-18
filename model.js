'use strict';
const $=s=>document.querySelector(s), T=THREE, rad=Math.PI/180, clamp=(a,b,c)=>Math.min(c,Math.max(b,a)), smooth=t=>t*t*(3-2*t);
const V=(...args)=>new T.Vector3(...args), stage=$('#stage'), canvas=$('#view');
const scene=new T.Scene(),camera=new T.PerspectiveCamera(31,1,.05,70), renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:true});
renderer.outputEncoding=T.sRGBEncoding;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.84;
const bones={},rig=new T.Group(),solids=[],emit=[],fx=[],floor=new T.Group(),axes=['L','R'];
scene.add(rig,floor);
function studio(){
 const room=new T.Scene(), box=new T.PlaneGeometry(1,1);
 room.background=new T.Color(.13,.145,.17);
 function card(p,w,h,power,color=[1,1,1]){
  const mat=new T.MeshBasicMaterial({color:new T.Color(...color).multiplyScalar(power),side:T.DoubleSide});
  const face=new T.Mesh(box,mat);face.position.set(...p);face.lookAt(0,0,0);face.scale.set(w,h,1);room.add(face)
 }
 card([-4,4,3],4,5,3.1);card([5,1,1],1.5,6,3.3);card([0,5,-2],7,3,3.6);card([1,0,5],3,1.9,.65);card([-4,1,-3],2,6,2.7);card([0,-4,0],7,8,.3);
 const gen=new T.PMREMGenerator(renderer);scene.environment=gen.fromScene(room,.035).texture;gen.dispose();
}
studio();
const lamps=[];
function sun(c,w,x,y,z){let l=new T.DirectionalLight(c,w);l.position.set(x,y,z);scene.add(l);lamps.push([l,w])}
sun(0xfff0df,1.75,-4,7,4);sun(0xc7dbff,.72,4,3,2);sun(0xfff1dd,1.95,1,5,-5);sun(0xffeee2,.45,0,0,4);
function gradient(glow){
 const c=document.createElement('canvas');c.width=c.height=128;const ctx=c.getContext('2d'),g=ctx.createRadialGradient(64,64,0,64,64,64);
 for(let [r,v] of [[0,1],[.18,.72],[.43,.34],[.7,.1],[1,0]])g.addColorStop(r,'rgba('+(glow?'160,225,255':'29,20,12')+','+v+')');
 ctx.fillStyle=g;ctx.fillRect(0,0,128,128);return new T.CanvasTexture(c);
}
const haze=gradient(true),shade=gradient(false);
function shadow(w,d,opacity,x=0,z=0){
 const o=new T.Mesh(new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({transparent:true,map:shade,depthWrite:false,opacity,toneMapped:false}));o.rotation.x=-Math.PI/2;o.position.set(x,0,z);floor.add(o);return o;
}
shadow(6.5,3.5,.35,.24,-.13);shadow(4.1,1.7,.19,0,.08);
const contacts=axes.map(()=>shadow(1.85,2.05,.69));
const finishes=[null,[.42,.009,.018,.72,.25],[.21,.005,.011,.69,.32],[.54,.018,.023,.69,.26],[.9,.48,.105,.84,.255],[.43,.19,.04,.87,.34],[.46,.51,.56,.85,.295],[.14,.16,.185,.85,.33],[.034,.041,.053,.65,.38],[.008,.009,.012,.19,.49],[.22,.45,.56,.48,.24],[.024,.24,.32,.61,.24]];
const paints=finishes.map(a=>a&&new T.MeshStandardMaterial({color:new T.Color(...a.slice(0,3)),metalness:a[3],roughness:a[4],envMapIntensity:1.12}));
const zones=['eyes','reactor','palms','knees','back','pilot'];
const lights={power:85,pulse:false,dim:false,...Object.fromEntries(zones.map(n=>[n,true]))};
function zone(n,z){return n==='Spine'?(z<0?'back':'reactor'):n==='Canopy'?'eyes':n==='Mark 43'?'pilot':n.includes('Wrist')?'palms':'knees'}
function flare(n,p,size,normal){
 const o=new T.Sprite(new T.SpriteMaterial({map:haze,transparent:true,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false}));
 const b=bones[n];o.position.copy(V(...p).sub(b.userData.p));o.scale.set(size,size,1);b.add(o);fx.push({o,z:zone(n,p[2]),normal:V(...normal),size})
}
function illuminate(t){
 const power=lights.power/100*(lights.pulse?.69+.31*Math.sin(t*.003):1);
 for(let [o,z] of emit){
  let v=lights[z]?power:0;
  o.material.emissive.setRGB(.56*v,1.75*v,2.4*v);o.material.color.setRGB(.025+.21*v,.047+.42*v,.055+.49*v);
 }
 const strength=lights.dim?.105:1;
 for(const [l,w] of lamps)l.intensity=w*strength;
 for(const m of paints)if(m)m.envMapIntensity=.77*strength;
 for(let {o,z,normal,size} of fx){
  let k=lights[z]?power:0;
  const point=o.getWorldPosition(V()),face=normal.clone().transformDirection(o.parent.matrixWorld).dot(camera.position.clone().sub(point).normalize());
  o.visible=k>0&&face>0;o.material.opacity=k*clamp(face*3,0,1)*.82;o.scale.setScalar(size*(.65+.55*k));
 }
}
async function loadFigure(){
 const res=await fetch('assets/mark44.bin');if(!res.ok)throw Error(res.statusText);
 const bytes=await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),data=new DataView(bytes);
 let i=4+data.getUint32(0,true);
 const [map,parts]=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,4,i-4)));
 for(const [n,[parent,p]] of Object.entries(map)){
  const b=bones[n]=new T.Group();b.name=n;b.userData.p=V(...p);
 }
 for(const [n,[parent,p]] of Object.entries(map)){
  const b=bones[n];b.position.copy(b.userData.p);if(parent)b.position.sub(bones[parent].userData.p);
  b.userData.base=b.position.clone();(bones[parent]||rig).add(b);
 }
 for(const [n,m,count,num] of parts){
  const pos=new Float32Array(count*3),norm=new Int8Array(count*3),ids=count<65536?new Uint16Array(num):new Uint32Array(num);
  for(let j=0;j<pos.length;j+=3){
   for(let k=0;k<3;k++)pos[j+k]=data.getInt16(i+k*2,true)/6000;
   for(let k=0;k<3;k++)norm[j+k]=data.getInt8(i+6+k);i+=9;
  }
  const wide=count>=65536;
  for(let j=0;j<num;j++){ids[j]=wide?data.getUint32(i,true):data.getUint16(i,true);i+=wide?4:2}
  // Front reactor and back turbines share the same Blender material.
  const sets={};if(m===10&&n==='Spine'){
   for(let j=0;j<num;j+=3){const z=pos[ids[j]*3+2];(sets[zone(n,z)]??=[]).push(ids[j],ids[j+1],ids[j+2])}
  }else sets[zone(n,0)]=ids;
  for(let [z,indices] of Object.entries(sets)){
   const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('normal',new T.BufferAttribute(norm,3,true));g.setIndex(new T.BufferAttribute(Array.isArray(indices)?new Uint16Array(indices):indices,1));
   const o=new T.Mesh(g,m===10?paints[m].clone():paints[m]);bones[n].add(o);solids.push(o);if(m===10)emit.push([o,z]);
  }
 }
 if(i!==bytes.byteLength)throw Error('Incomplete geometry');
 flare('Spine',[0,3.06,.53],.56,[0,0,1]);
 for(const side of axes){
  const s=side==='L'?1:-1;
  for(const y of [3.32,3.61])flare('Spine',[s*.21,y,-.63],.42,[0,0,-1]);
  flare('Kneecap.'+side,[s*.65,1.39,.53],.48,[0,0,1]);flare('Wrist.'+side,[s*1.15,1.92,.25],.6,[-s,0,0]);
  flare('Canopy',[s*.11,3.77,.67],.27,[0,0,1]);flare('Mark 43',[s*.05,3.79,.504],.16,[0,0,1])
 }
}
function apply(p){
 const turn=(n,x=0,y=0,z=0)=>bones[n].rotation.set(x*rad,y*rad,z*rad,'ZYX');
 const hatch=p.hatch/100;
 turn('Spine',p.lean,p.twist,p.tilt);turn('Canopy',-92*clamp((hatch-.17)/.83,0,1));turn('Mark 43',0,p.pilot);
 axes.forEach((a,j)=>{
  const s=j?-1:1,u='.'+a,v=k=>p[k+a];
  turn('Clavicle hatch'+u,-54*clamp(hatch/.49,0,1));turn('Breastplate'+u,0,48*s*clamp((hatch-.32)/.68,0,1));
  turn('Shoulder'+u,-v('arm'),s*v('swing'),s*v('spread'));
  turn('Pauldron'+u,v('arm')*.24,0,-s*v('spread')*.36);
  turn('Elbow'+u,-v('bend'),s*v('roll'));turn('Wrist'+u,v('wrist'),s*v('turn'),-s*9+s*v('palm')*.95);
  const fist=(v('fist')-v('palm')*.68)/100, slide=v('guard')/100;
  for(let k=1;k<=4;k++){turn('Finger '+k+u,0,0,-s*31*fist);turn('Tip '+k+u,0,0,-s*32*fist)}
  turn('Thumb'+u,-23*fist);
  const b=bones['Slide'+u];b.position.copy(b.userData.base).add(V(-.02*s,.27,.11).multiplyScalar(slide));
  turn('Hip'+u,-v('hip'),s*v('yaw'),s*v('wide'));turn('Knee'+u,v('knee'));turn('Kneecap'+u,v('knee')*.48);
  turn('Ankle'+u,v('ankle'),s*(9+v('foot')));turn('Toe'+u,v('toe'));
 });
 // Give raised hands and the open helmet extra headroom at the default zoom.
 const above=Math.max(p.armL,p.armR);
 framing=Math.max(hatch,clamp((above-94)/33,0,1)*1.9,p.jump*2);
 lift=.185*framing;
 rig.position.y=0;rig.updateMatrixWorld(true);
 const feet=axes.map(a=>{
  const ankle=bones['Ankle.'+a],toe=bones['Toe.'+a];
  const samples=[...[-.28,.28].flatMap(x=>[V(x,-.47,-.38).applyMatrix4(ankle.matrixWorld),V(x,-.12,.27).applyMatrix4(toe.matrixWorld)]),V(0,-.12,.38).applyMatrix4(toe.matrixWorld)];
  return [Math.min(...samples.map(x=>x.y)),ankle.getWorldPosition(V())]
 });
 rig.position.y=-Math.min(...feet.map(f=>f[0]))+p.jump;
 feet.forEach(([height,v],i)=>{contacts[i].position.set(v.x,.001,v.z+.1);contacts[i].material.opacity=.72*Math.exp(-5*(height+rig.position.y))});
 rig.updateMatrixWorld(true)
}
let lift=0,framing=0;
let view={yaw:-.4,pitch:.145,zoom:1,x:0,y:0},W=1,H=1,ready=false;
function project(){
 const dist=(2.45+.16*framing)/Math.tan(camera.fov*rad*.5)*Math.max(1,.88/camera.aspect)/view.zoom;
 const target=V(0,2.04+lift,0);
 camera.position.copy(V().setFromSphericalCoords(dist,Math.PI/2-view.pitch,view.yaw)).add(target);
 camera.lookAt(target);
 camera.translateX(-view.x*dist/H*.55);camera.translateY(view.y*dist/H*.55);camera.updateMatrixWorld();
}
function render(t=performance.now()){
 project();illuminate(t);renderer.render(scene,camera)
}
function resize(){
 W=stage.clientWidth;H=stage.clientHeight;camera.aspect=W/H;camera.updateProjectionMatrix();
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.85));renderer.setSize(W,H,false);
 if(ready)drawSoon()
}
new ResizeObserver(resize).observe(stage);

// Make the six tiles from this exact rig at load time. Keep them for later tab switches.
const thumbnails=[];
function makeThumbnails(){
 const saved=view;
 renderer.setPixelRatio(1);renderer.setSize(336,248,false);
 camera.aspect=336/248;camera.updateProjectionMatrix();
 for(let i=0;i<moves.length;i++){
  view={yaw:[-.56,.73,-.41,-.22,.48,-.21][i],pitch:[.16,.14,.28,.06,.18,.12][i],
    x:0,y:[0,0,-.078,.024,.025,.41][i]*H,zoom:[1.01,.99,1.14,.97,.89,1.77][i]};
  apply({...neutral,...moves[i][2]});render();
  thumbnails.push(canvas.toDataURL('image/png'))
 }
 view=saved;apply(pose);resize()
}
