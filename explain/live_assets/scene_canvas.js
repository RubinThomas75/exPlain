/* Draw motion behind the accessible HTML labels; the model never supplies drawing code. */
// Compact scenes place labels below icons, so connectors use side ports and clear the label width.
function compactVisualGeometry(a,b,width) {
  const dx=b.x-a.x,dy=b.y-a.y;
  if(Math.abs(dy)<18){
    const forward=dx>=0;
    const start={x:forward?a.right:a.left,y:a.y},end={x:forward?b.left:b.right,y:b.y};
    const bend=(forward?1:-1)*Math.max(18,Math.abs(end.x-start.x)*.5);
    return {start,end,c1:{x:start.x+bend,y:start.y},c2:{x:end.x-bend,y:end.y}};
  }
  if(Math.abs(dx)<24){
    const rightRail=Math.max(a.nodeRight,b.nodeRight)+16;
    const side=rightRail<width-12?1:-1;
    const rail=side>0?rightRail:Math.min(a.nodeLeft,b.nodeLeft)-16;
    const start={x:side>0?a.right:a.left,y:a.y};
    const end={x:side>0?b.right:b.left,y:b.y};
    return {start,end,c1:{x:rail,y:a.y+Math.max(18,dy*.2)},
      c2:{x:rail,y:b.y-Math.max(18,dy*.2)}};
  }
  const side=dx>0?1:-1;
  const start={x:side>0?a.right:a.left,y:a.y};
  const end={x:side>0?b.left:b.right,y:b.y};
  return {start,end,
    c1:{x:side>0?a.nodeRight+16:a.nodeLeft-16,y:a.y+Math.max(18,dy*.2)},
    c2:{x:side>0?b.nodeLeft-16:b.nodeRight+16,y:b.y-Math.max(18,dy*.2)}};
}

function createSceneCanvas(canvas, visual) {
  const ctx=canvas.getContext?.('2d');
  if(!ctx)return {render(){}};
  visual.dataset.canvas='true';
  let count=0, active=false, frame=0, kind='flow', visualStyle='', links=[], paths=[], width=0, height=0, transitionStart=0;
  const raf=globalThis.requestAnimationFrame?.bind(globalThis);
  const cancel=globalThis.cancelAnimationFrame?.bind(globalThis);
  const colors={flow:'#e3e0da',timeline:'#d7ba93',comparison:'#e68a79',data_flow:'#91ced8'};
  function geometry(a,b){
    if(visualStyle==='visual_scene'&&kind==='comparison'){
      const side=a.x<=b.x?1:-1;
      return {start:{x:side>0?a.right:a.left,y:a.y},end:{x:b.x,y:b.top},
        c1:{x:(side>0?a.right:a.left)+side*48,y:a.y+18},
        c2:{x:b.x-side*50,y:b.top-50}};
    }
    if(visualStyle==='visual_scene'&&width<=620)return compactVisualGeometry(a,b,width);
    const horizontal=visualStyle==='visual_scene'?width>620&&kind!=='comparison':Math.abs(a.y-b.y)<36;
    const forward=horizontal?a.x<=b.x:a.y<=b.y;
    const start=horizontal?{x:forward?a.right:a.left,y:a.y}:{x:a.x,y:forward?a.bottom:a.top};
    const end=horizontal?{x:forward?b.left:b.right,y:b.y}:{x:b.x,y:forward?b.top:b.bottom};
    const bend=horizontal?(forward?1:-1)*Math.max(18,Math.abs(end.x-start.x)*.5):
      (forward?1:-1)*Math.max(18,Math.abs(end.y-start.y)*.5);
    const c1=horizontal?{x:start.x+bend,y:start.y}:{x:start.x,y:start.y+bend};
    const c2=horizontal?{x:end.x-bend,y:end.y}:{x:end.x,y:end.y-bend};
    return {start,end,c1,c2};
  }
  function point(path,t){
    const u=1-t;
    return {x:u*u*u*path.start.x+3*u*u*t*path.c1.x+3*u*t*t*path.c2.x+t*t*t*path.end.x,
            y:u*u*u*path.start.y+3*u*u*t*path.c1.y+3*u*t*t*path.c2.y+t*t*t*path.end.y};
  }
  function pathLength(path){
    let length=0,last=path.start;
    for(let i=1;i<=20;i++){
      const next=point(path,i/20);
      length+=Math.hypot(next.x-last.x,next.y-last.y);last=next;
    }
    return length;
  }
  function layout(){
    const bounds=visual.getBoundingClientRect();
    width=bounds.width;height=bounds.height;
    if(!width||!height){paths=[];return;}
    const ratio=Math.min(globalThis.devicePixelRatio||1,2);
    const pixelWidth=Math.round(width*ratio),pixelHeight=Math.round(height*ratio);
    if(canvas.width!==pixelWidth||canvas.height!==pixelHeight){canvas.width=pixelWidth;canvas.height=pixelHeight;}
    ctx.setTransform(ratio,0,0,ratio,0,0);
    const nodes=[...visual.querySelectorAll('.diagram-step')].slice(0,count).map(node=>{
      const nodeRect=node.getBoundingClientRect();
      const r=(visualStyle==='visual_scene'?node.querySelector?.('.visual-node-symbol'):null)?.getBoundingClientRect()||
        nodeRect;
      return {x:r.left+r.width/2-bounds.left,y:r.top+r.height/2-bounds.top,
        top:r.top-bounds.top,bottom:r.bottom-bounds.top,left:r.left-bounds.left,right:r.right-bounds.left,
        nodeLeft:nodeRect.left-bounds.left,nodeRight:nodeRect.right-bounds.left};
    });
    paths=links.filter(link=>Math.max(link.from,link.to)<=nodes.length).map(link=>{
      const path=geometry(nodes[link.from-1],nodes[link.to-1]);
      return {link,path,length:pathLength(path)};
    });
  }
  function draw(now=0){
    const moving=active&&now-transitionStart<750;
    const cameraMoving=visualStyle==='visual_scene'&&now-transitionStart<850;
    if(cameraMoving)layout();
    if(width&&height){
      ctx.clearRect(0,0,width,height);
      ctx.strokeStyle=ctx.fillStyle=colors[kind];ctx.lineWidth=2.5;
      for(const {link,path,length} of paths){
        ctx.strokeStyle=ctx.fillStyle=link.status==='proposed'?'#e6c98d':link.from>link.to?'#dfa779':colors[kind];
        ctx.setLineDash(link.status==='proposed'?[7,6]:[]);
        const entering=moving&&Math.max(link.from,link.to)===count;
        const t=entering?Math.min(1,Math.max(0,(now-transitionStart)/650)):1;
        // Draw the new connection into place instead of popping in at full length.
        if(entering){ctx.setLineDash([length,length]);ctx.lineDashOffset=length*(1-t);}
        ctx.beginPath();ctx.moveTo(path.start.x,path.start.y);
        ctx.bezierCurveTo(path.c1.x,path.c1.y,path.c2.x,path.c2.y,path.end.x,path.end.y);ctx.stroke();
        if(entering){ctx.setLineDash(link.status==='proposed'?[7,6]:[]);ctx.lineDashOffset=0;}
        if(t>.15){
          const tip=point(path,t),tail=point(path,Math.max(0,t-.025));
          const angle=Math.atan2(tip.y-tail.y,tip.x-tail.x);
          ctx.save();ctx.translate(tip.x,tip.y);ctx.rotate(angle);
          ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-9,-4);ctx.lineTo(-9,4);ctx.closePath();ctx.fill();
          ctx.restore();
        }
        if(moving&&(kind==='data_flow'||visualStyle==='visual_scene')&&Math.max(link.from,link.to)===count){
          const p=point(path,Math.min(1,(now-transitionStart)/750));
          ctx.beginPath();ctx.arc(p.x,p.y,4,0,Math.PI*2);ctx.fill();
        }
      }
    }
    if((moving||cameraMoving)&&raf)frame=raf(draw);
  }
  globalThis.addEventListener?.('resize',()=>{
    if(frame&&cancel)cancel(frame);
    layout();
    draw(globalThis.performance?.now?.()||0);
  });
  return {render(plan,visible,animate){
    if(frame&&cancel)cancel(frame);
    count=visible;kind=colors[plan.kind]?plan.kind:'flow';visualStyle=plan.visual_style||'';
    active=!!animate&&!globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    const length=visual.querySelectorAll('.diagram-step').length;
    links=Array.isArray(plan.links)&&plan.links.length<=8&&plan.links.every(link=>
      Number.isInteger(link?.from)&&Number.isInteger(link?.to)&&link.from>=1&&link.to>=1&&
      link.from!==link.to&&Math.max(link.from,link.to)<=length)
      ?plan.links:Array.from({length:length-1},(_,i)=>({from:i+1,to:i+2}));
    transitionStart=globalThis.performance?.now?.()||0;
    layout();draw(transitionStart);
  }};
}
if(typeof module!=='undefined')module.exports={createSceneCanvas,compactVisualGeometry};
