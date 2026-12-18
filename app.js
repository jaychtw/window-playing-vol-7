'use strict';
const paths={
 audio:'M11 4 5 9H2v6h3l6 5Zm4 5q3 3 0 6m3-9q6 6 0 12',mute:'M11 4 5 9H2v6h3l6 5Zm5 5 6 6m0-6-6 6',
 photo:'M3 6h4l2-3h6l2 3h4q1 0 1 2v10q0 2-2 2H4q-2 0-2-2V8q0-2 1-2M16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 screen:'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',fit:'M3 9V5h4m10 0h4v4m0 6v4h-4M7 19H3v-4M9 9h6v6H9z',
 actions:'M14 2 4 14h7l-1 8 10-13h-7z',pose:'M14 4a2 2 0 1 1-4 0 2 2 0 1 1 4 0M3 8l9 2 9-2m-9 2v5m-6 7 6-7 6 7',
 lights:'M9 18c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9zm1 3h4',
 orbit:'M2 12a10 4 0 1 0 20 0 10 4 0 1 0-20 0M12 2a4 10 0 1 0 0 20 4 10 0 1 0 0-20',
 pan:'M5 12V6a1.6 1.6 0 1 1 3.2 0v5-7a1.6 1.6 0 1 1 3.2 0v7-8a1.6 1.6 0 1 1 3.2 0v8-5a1.6 1.6 0 1 1 3.2 0v7l1.6-2a1.6 1.6 0 1 1 2.5 2l-4.5 7q-1 2-5 2-7 0-7.4-7z',
 minus:'M20 20l-5-5m2-5a7 7 0 1 1-14 0 7 7 0 1 1 14 0M7 10h6',plus:'M20 20l-5-5m2-5a7 7 0 1 1-14 0 7 7 0 1 1 14 0M7 10h6m-3-3v6',
 spin:'M4 9c-6 4 2 8 8 8 13 0 13-10 0-10H7m3-3L7 7l3 3m2 2v8',
 reset:'M3 4v6h6M3 10a9 9 0 1 1 2 8',pause:'M8 5v14m8-14v14',play:'M6 4v16l13-8z',
 eyes:'M2 12Q12-3 22 12 12 27 2 12m13 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 reactor:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0m-4 0a5 5 0 1 1-10 0 5 5 0 1 1 10 0',
 knees:'M5 3h6l-1 7-5 3zm1 13 6-4 5 7-5 3zM16 8l4-4m-3 7h5',back:'M5 4h5v6H5zM14 4h5v6h-5zM5 14h5v6H5zM14 14h5v6h-5z',pilot:'M4 10a8 8 0 1 1 16 0v6l-5 5H9l-5-5zm0 0 8 3 8-3',
};
const icon=n=>'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.85"><path d="'+paths[n]+'"/></svg>';
let zh=false,tab='actions',side='L',part='arm',pan=false,spin=false,pins=true,frame=0,last=0;
const tr=(a,b)=>zh?b:a;
const names={actions:['Actions','動作'],pose:['Pose','姿勢'],lights:['Lights','燈光'],audio:['Sound','音效'],photo:['Save photo','儲存照片'],screen:['Fullscreen','全螢幕'],orbit:['Orbit','旋轉'],pan:['Pan','平移'],minus:['Zoom out','縮小'],plus:['Zoom in','放大'],fit:['Recenter view','重設視角'],spin:['Auto rotate','自動旋轉'],reset:['Reset pose','重設姿勢'],pause:['Pause','暫停'],play:['Resume','繼續'],torso:['Torso','軀幹'],hatch:['Cockpit','駕駛艙'],arm:['Shoulder','肩膀'],bend:['Elbow & guard','手肘與護甲'],wrist:['Wrist & hand','手腕與手掌'],hip:['Hip','髖關節'],knee:['Knee','膝蓋'],foot:['Ankle & toe','腳踝與腳尖'],eyes:['Eyes','眼睛'],reactor:['Arc reactor','反應爐'],palms:['Palms','掌心'],knees:['Knees','膝蓋'],back:['Back thrusters','背部推進器'],pilot:['Mark 43','馬克 43']};
const label=n=>tr(...names[n]), pressed=(el,on)=>el.setAttribute('aria-pressed',String(on));
function button(id,fn,show=false,image=id,on){
 const el=$('#'+id),name=label(image==='mute'?'audio':image);
 el.innerHTML=icon(image)+(show?name:'');el.setAttribute('aria-label',name);el.title=name;el.onclick=fn;
 if(on!==undefined)pressed(el,on)
}
function syncMovie(){
 const hatchLabel=$('[data-move="5"] span');
 if(hatchLabel)hatchLabel.textContent=pose.hatch>95?tr('Close cockpit','關閉駕駛艙'):tr('Open cockpit','開啟駕駛艙');
 $('#pause').hidden=$('#progress').hidden=!movie;
 if(movie)button('pause',freeze,false,frozen?'play':'pause');
 document.querySelectorAll('.tile').forEach((el,i)=>pressed(el,movie?.id===i));
}
function ui(){
 document.documentElement.lang=zh?'zh-Hant':'en';
 $('#lang').textContent=zh?'EN':'繁中';$('#lang').onclick=()=>{zh=!zh;ui()};
 button('audio',()=>{muted=!muted;sound(450,600,.12);ui()},false,muted?'mute':'audio',!muted);
 button('photo',capture);button('screen',()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen());
 $('#screen').hidden=!document.fullscreenEnabled;
 for(const id of ['actions','pose','lights'])button(id,()=>{tab=id;pan=false;if(tab==='pose')spin=false;ui()},true,id,tab===id);
 button('reset',()=>{if(ready)start(-1)},true);
 button('orbit',()=>{pan=false;spin=false;ui()},false,'orbit',!pan&&!spin);
 button('pan',()=>{pan=!pan;spin=false;ui()},false,'pan',pan);
 button('minus',()=>zoom(.83));button('plus',()=>zoom(1.2));
 button('fit',()=>{view={yaw:-.4,pitch:.145,x:0,y:0,zoom:1};spin=pan=false;ui()});
 button('spin',()=>{spin=!spin;pan=false;ui()},false,'spin',spin);
 canvas.setAttribute('aria-label',tr('Hulkbuster. Arrow keys rotate, plus and minus zoom.','浩克毀滅者。方向鍵旋轉，加減鍵縮放。'));
 $('#hint').textContent=pan?tr('Drag to pan  ·  Scroll to zoom','拖曳平移  ·  滾輪縮放'):tab==='pose'?tr('Drag a joint to pose  ·  Drag the background to orbit','拖曳關節調整姿勢  ·  拖曳背景旋轉'):tr('Drag to orbit  ·  Scroll to zoom','拖曳旋轉  ·  滾輪縮放');
 panel();drawSoon()
}
const toggle=(id,text,state,img='')=>'<button class="switch" id="'+id+'" aria-pressed="'+state+'">'+img+text+'<i></i></button>';
const line=(title,t)=>'<div class="line"><strong>'+title+'</strong>'+t+'</div>';
function range(k,title,min,max){
 return '<label class="range"><span>'+title+'<output></output></span><input aria-label="'+title+'" type="range" min="'+min+'" max="'+max+'" data-key="'+k+'"></label>'
}
const paired=()=>!['torso','hatch'].includes(part);
const key=k=>k+(paired()?side:'');
function panel(){
 const content=$('#content');
 if(tab==='actions'){
  content.innerHTML=line(tr('Action presets','預設動作'),toggle('loop',tr('Loop','循環'),loop))+'<div class="tiles">'+moves.map(([en,tw],i)=>'<button class="tile" data-move="'+i+'"><img draggable="false" alt="" '+(thumbnails[i]?'src="'+thumbnails[i]+'"':'')+'><span>'+tr(en,tw)+'</span></button>').join('')+'</div>';
  $('#loop').onclick=e=>pressed(e.currentTarget,loop=!loop);
  content.querySelectorAll('.tile').forEach((el,i)=>el.onclick=()=>{if(ready)start(i)})
 }else if(tab==='pose'){
  content.innerHTML=line(tr('Articulation','可動關節'),toggle('pins',tr('Show joints','顯示關節'),pins))+
  '<div class="row"><select aria-label="'+tr('Joint','關節')+'">'+Object.keys(controls).map(id=>'<option value="'+id+'" '+(id===part?'selected':'')+'>'+label(id)+'</option>').join('')+'</select>'+
  (paired()?'<div class="pair">'+axes.map((a,i)=>'<button aria-pressed="'+(side===a)+'">'+tr(a,i?'右':'左')+'</button>').join('')+'</div>':'')+'</div>'+
  controls[part].map(([k,en,tw,min,max])=>range(key(k),tr(en,tw),min,max)).join('')+
  '<div class="row extras"><button class="mini" id="zero">'+icon('reset')+tr('Reset joint','重設關節')+'</button>'+(paired()?'<button class="mini" id="copy">'+tr('Copy to '+(side==='L'?'right':'left'),side==='L'?'複製到右側':'複製到左側')+'</button>':'')+'</div>';
  $('#pins').onclick=e=>{pressed(e.currentTarget,pins=!pins);makePins();drawSoon()};
  $('select').onchange=e=>{part=e.target.value;panel();$('select').focus();drawSoon()};
  content.querySelectorAll('.pair button').forEach((el,i)=>el.onclick=()=>{side=axes[i];panel();drawSoon()});
  $('#zero').onclick=()=>{stop();for(let [k] of controls[part])pose[key(k)]=0;pose.jump=0;update()};
  if(paired())$('#copy').onclick=()=>{stop();for(let [k] of controls[part])pose[k+(side==='L'?'R':'L')]=pose[key(k)];update()}
 }else{
  content.innerHTML=line(tr('Light zones','發光部位'),toggle('all',tr('All','全部'),zones.every(z=>lights[z])))+'<div class="zoneList">'+zones.map(z=>toggle(z,label(z),lights[z],icon(z==='palms'?'pan':z))).join('')+'</div>'+
   range('power',tr('Brightness','亮度'),0,100)+'<div class="row extras">'+toggle('pulse',tr('Pulse','脈衝'),lights.pulse)+toggle('dim',tr('Dim studio','暗房'),lights.dim)+'</div>';
  for(const z of [...zones,'all','pulse','dim'])$('#'+z).onclick=()=>{
   if(z==='all'){const val=!zones.every(i=>lights[i]);zones.forEach(i=>lights[i]=val)}
   else lights[z]=!lights[z];
   document.body.classList.toggle('dim',lights.dim);pressed($('#'+z),lights[z]);zones.forEach(i=>pressed($('#'+i),lights[i]));pressed($('#all'),zones.every(i=>lights[i]));sound(490,650,.08);drawSoon()
  }
 }
 for(let el of content.querySelectorAll('input'))el.oninput=()=>{let k=el.dataset.key;if(k==='power')lights.power=+el.value;else{stop();pose[k]=+el.value;pose.jump=0}update()};
 syncMovie();syncValues();makePins()
}
function syncValues(){
 for(let el of document.querySelectorAll('input')){
  let k=el.dataset.key,v=Math.round(k==='power'?lights.power:pose[k]);el.value=v;el.parentNode.querySelector('output').textContent=v+(+el.max===100&&!k.startsWith('knee')?'%':'°')
 }
}
function update(){if(ready)apply(pose);syncValues();drawSoon()}
const jointNames={Spine:'torso',Pelvis:'torso',Canopy:'hatch','Mark 43':'hatch',Breastplate:'hatch','Clavicle hatch':'hatch',Shoulder:'arm',Pauldron:'arm',Elbow:'bend',Slide:'bend',Wrist:'wrist',Thumb:'wrist',Hip:'hip',Knee:'knee',Kneecap:'knee',Ankle:'foot',Toe:'foot'};
let markers=[];
function makePins(){
 $('#markers').replaceChildren();markers=[];if(tab!=='pose'||!pins||pan||!ready)return;
 for(let n of ['Spine','Canopy',...axes.flatMap(a=>['Shoulder','Elbow','Wrist','Hip','Knee','Ankle'].map(k=>k+'.'+a))]){
  const [k,a]=n.split('.'),el=document.createElement('button'),partName=jointNames[k];el.className='marker'+(part===partName&&(!a||side===a)?' active':'');
  el.setAttribute('aria-label',label(partName)+(a?' '+a:''));el.dataset.bone=n;$('#markers').append(el);markers.push({el,n});
  el.onclick=e=>{if(e.detail===0)selectJoint(n)}
 }
}
function alignPins(){
 for(let {el,n} of markers){
  const v=bones[n].getWorldPosition(V());if(n==='Canopy')v.copy(V(0,-.1,.5).applyMatrix4(bones[n].matrixWorld));
  v.project(camera);el.style.left=((v.x+1)*W/2-10)+'px';el.style.top=((1-v.y)*H/2-10)+'px'
 }
}
function selectJoint(n){
 const [joint,a]=n.split('.');part=jointNames[joint]||'wrist';if(a)side=a;panel();drawSoon()
}
function drawSoon(){if(!frame)frame=requestAnimationFrame(tick)}
function tick(now){
 frame=0;if(!ready)return;
 if(spin)view.yaw+=Math.min(60,now-last)*.00042;last=now;
 step(now);render(now);alignPins();
 if(spin||(movie&&!frozen)||lights.pulse)drawSoon()
}
function zoom(k){view.zoom=clamp(view.zoom*k,.55,3.5);drawSoon()}
const ray=new T.Raycaster(),pointers=new Map();let drag='';
function hit(e){
 const r=canvas.getBoundingClientRect();ray.setFromCamera({x:2*(e.clientX-r.left)/W-1,y:1-2*(e.clientY-r.top)/H},camera);
 return ray.intersectObjects(solids)[0]?.object.parent.name
}
stage.onpointerdown=e=>{
 if(!ready)return;
 stage.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(spin){spin=false;pressed($('#spin'),false);pressed($('#orbit'),true)}
 drag='orbit';
 if(pan||e.button!==0||e.shiftKey||pointers.size>1){drag='pan';return}
 if(tab==='pose'){
  const n=e.target.dataset.bone||hit(e);
  if(n){stop();pose.jump=0;drag='joint';selectJoint(n);update()}
 }
};
function pinch(){
 const [a,b]=pointers.values();return [Math.hypot(b.x-a.x,b.y-a.y)||1,(a.x+b.x)/2,(a.y+b.y)/2]
}
stage.onpointermove=e=>{
 const p=pointers.get(e.pointerId);if(!p)return;
 const multi=pointers.size>=2,prev=multi&&pinch(),dx=e.clientX-p.x,dy=e.clientY-p.y;p.x=e.clientX;p.y=e.clientY;
 if(multi){let [d,x,y]=pinch();zoom(d/prev[0]);view.x+=x-prev[1];view.y+=y-prev[2]}
 else if(drag==='pan'){view.x+=dx;view.y+=dy}
 else if(drag==='joint'){
  let rows=controls[part],s=side==='L'?1:-1;
  function move(row,d){if(row){const [k,,,min,max]=row;pose[key(k)]=clamp(pose[key(k)]+d*340/H,min,max)}}
  if(part==='torso'){move(rows[0],dx);move(rows[1],dy)}
  else{move(rows[0],-dy);move(rows[1],dx*(paired()?s:1))}
  update()
 }else{view.yaw-=dx*.009;view.pitch=clamp(view.pitch+dy*.008,-1.2,1.35)}
 drawSoon()
};
stage.onpointercancel=stage.onpointerup=stage.onlostpointercapture=e=>{pointers.delete(e.pointerId)};
stage.oncontextmenu=e=>e.preventDefault();
stage.onwheel=e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0012))};
canvas.onkeydown=e=>{
 if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','=','-','Home'].includes(e.key)){
  e.preventDefault();if(e.key==='Home')$('#fit').click();else if(e.key.length===1)zoom(e.key==='-'?.85:1.15);
  else{view.yaw+=e.key==='ArrowLeft'?.14:e.key==='ArrowRight'?-.14:0;view.pitch=clamp(view.pitch+(e.key==='ArrowUp'?.1:e.key==='ArrowDown'?-.1:0),-1.2,1.35);drawSoon()}
 }
};
function capture(){
 if(!ready)return;
 render();const c=document.createElement('canvas');c.width=canvas.width;c.height=canvas.height;const ctx=c.getContext('2d');ctx.fillStyle=lights.dim?'#20252e':'#f5f5f2';ctx.fillRect(0,0,c.width,c.height);ctx.drawImage(canvas,0,0);
 const a=document.createElement('a');a.href=c.toDataURL();a.download='Hulkbuster.png';a.click()
}
ui();resize();
loadFigure().then(()=>{
 flash.position.set(.35,-.18,.02);bones['Wrist.R'].add(flash);makeThumbnails();ready=true;$('#loading').hidden=true;apply(pose);ui();resize()
}).catch(e=>{$('#loading').textContent='Could not load the model. Reload to retry.';console.error(e)});
