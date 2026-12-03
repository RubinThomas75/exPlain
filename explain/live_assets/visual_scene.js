/* App-owned visual grammar for small, validated explanation graphs. */
const VISUAL_SYMBOLS={
  document:'<path d="M19 8h25l10 10v38H19zM44 8v10h10M27 29h19M27 37h15M27 45h19"/>',
  process:'<circle cx="36" cy="36" r="25"/><circle cx="36" cy="36" r="13" stroke-dasharray="3 5"/><path d="M36 25v22M25 36h22"/>',
  store:'<ellipse cx="36" cy="20" rx="23" ry="8"/><path d="M13 20v32c0 6 10 9 23 9s23-3 23-9V20M13 37c0 6 10 9 23 9s23-3 23-9"/>',
  person:'<circle cx="36" cy="25" r="9"/><path d="M17 57c1-14 10-21 19-21s18 7 19 21"/>',
  event:'<path d="M10 20h52v34H10zM10 20l26 20 26-20M18 13h36"/>',
  code:'<path d="M25 22L13 36l12 14M47 22l12 14-12 14M41 18L31 54"/>',
  delta:'<path d="M12 52l14-15 10 8 23-25M46 20h13v13"/>',
  decision:'<path d="M36 8l27 28-27 28L9 36zM36 25v15M36 49h.1"/>',
  service:'<rect x="12" y="13" width="48" height="46" rx="6"/><circle cx="25" cy="27" r="3"/><circle cx="47" cy="27" r="3"/><circle cx="25" cy="46" r="3"/><circle cx="47" cy="46" r="3"/><path d="M28 27h16M25 30v13M47 30v13M28 46h16"/>',
  result:'<circle cx="36" cy="36" r="26"/><path d="M22 36l10 10 19-22"/>',
  clock:'<circle cx="36" cy="36" r="26"/><path d="M36 19v18l13 8"/>',
  shield:'<path d="M36 7l23 10v19c0 15-9 24-23 29-14-5-23-14-23-29V17zM25 36l8 8 15-18"/>'
};

function visualSceneLayout(plan) {
  const n=plan.beats.length;
  const links=plan.links.filter(link=>link.from<link.to);
  const edges=new Set(links.map(link=>`${link.from}:${link.to}`));
  const path=edges.size===n-1 && Array.from({length:n-1},(_,i)=>
    edges.has(`${i+1}:${i+2}`)).every(Boolean);
  if(plan.kind==='comparison' && n===3) {
    return {shape:'comparison',wide:[[320,210],[680,210],[500,425]],
      compact:[[135,245],[365,245],[250,510]]};
  }
  if(path) {
    return {shape:plan.kind==='timeline'?'timeline':'path',
      wide:Array.from({length:n},(_,i)=>[n===1?500:105+790*i/(n-1),275]),
      compact:Array.from({length:n},(_,i)=>[250,n===1?375:100+530*i/(n-1)])};
  }
  const ranks=Array(n).fill(0);
  for(let i=0;i<n;i++)for(const link of links)if(link.from===i+1)
    ranks[link.to-1]=Math.max(ranks[link.to-1],ranks[i]+1);
  const maxRank=Math.max(...ranks);
  const wide=[],compact=[];
  for(let rank=0;rank<=maxRank;rank++){
    const members=ranks.map((value,index)=>value===rank?index:-1).filter(index=>index>=0);
    for(let index=0;index<members.length;index++){
      const node=members[index];
      wide[node]=[maxRank?105+790*rank/maxRank:500,
        members.length===1?280:115+330*index/(members.length-1)];
      compact[node]=[members.length===1?250:85+330*index/(members.length-1),
        maxRank?100+530*rank/maxRank:375];
    }
  }
  return {shape:'network',wide,compact};
}

function createVisualScene(root,plan,canvas) {
  const layout=visualSceneLayout(plan);
  root.className='diagram-steps visual-scene';
  root.dataset.phase='static';
  root.dataset.sceneShape=layout.shape;
  const nodes=plan.beats.map((beat,index)=>{
    const node=document.createElement('div');
    node.className='diagram-step visual-node';node.dataset.visible='false';node.dataset.focus='false';
    node.setAttribute('role','img');
    node.setAttribute('aria-label',`${beat.label}. ${beat.detail}`);
    const [wideX,wideY]=layout.wide[index],[compactX,compactY]=layout.compact[index];
    node.style.setProperty('--wide-x',`${wideX/1000*100}%`);node.style.setProperty('--wide-y',`${wideY/600*100}%`);
    node.style.setProperty('--compact-x',`${compactX/500*100}%`);node.style.setProperty('--compact-y',`${compactY/760*100}%`);
    const symbol=VISUAL_SYMBOLS[beat.symbol]||VISUAL_SYMBOLS.process;
    const icon=document.createElement('span');icon.className='visual-node-symbol';
    icon.innerHTML=`<svg viewBox="0 0 72 72" aria-hidden="true"><g>${symbol}</g></svg>`;
    const label=document.createElement('strong');label.className='visual-node-label';label.textContent=beat.label;
    node.append(icon,label);
    if(beat.cue){const cue=document.createElement('small');cue.className='visual-node-cue';cue.textContent=beat.cue;node.append(cue);}
    const incoming=plan.links.filter(link=>link.to===index+1);
    if(incoming.length && incoming.every(link=>link.status==='proposed'))node.dataset.proposed='true';
    return node;
  });
  const stage=document.createElement('div');stage.className='visual-scene-stage';
  const count=document.createElement('span');count.className='visual-scene-count';
  const focus=document.createElement('span');focus.className='visual-scene-focus';
  stage.append(count,focus);
  root.replaceChildren(canvas,...nodes,stage);
  const movingPath=layout.shape==='path'||layout.shape==='timeline';
  const strongFocus=movingPath&&nodes.length>=4;
  root.dataset.strongFocus=String(strongFocus);
  const place=(node,x,y,scale)=>{
    node.style.setProperty('--view-x',`${x}%`);
    node.style.setProperty('--view-y',`${y}%`);
    node.style.setProperty('--view-scale',String(scale));
  };
  function select(index){
    if(movingPath){
      root.dataset.phase='focus';
      const center=strongFocus?60:58,spacing=strongFocus?42:36;
      nodes.forEach((node,i)=>place(node,center+spacing*(i-index),49,
        i===index?(strongFocus?1.5:1.16):(strongFocus?.68:.77)));
    }
    nodes.forEach((node,i)=>node.dataset.focus=String(i===index));
    count.textContent=index<0?'':`${String(index+1).padStart(2,'0')} / ${String(nodes.length).padStart(2,'0')}`;
    focus.textContent=index<0?'':plan.beats[index].cue||plan.beats[index].label;
  }
  select(-1);
  return {nodes,select,reset(){nodes.forEach(node=>node.dataset.visible='false');select(-1);},
    finish(){
      nodes.forEach(node=>node.dataset.visible='true');
      select(-1);
      if(movingPath){
        root.dataset.phase='overview';
        nodes.forEach((node,i)=>{
          for(const [name,columns] of [['wide',Math.min(3,nodes.length)],['compact',Math.min(2,nodes.length)]]){
            const rows=Math.ceil(nodes.length/columns);
            const row=Math.floor(i/columns),column=row%2?columns-1-i%columns:i%columns;
            const x=columns===2?30+40*column:100*(column+.5)/columns;
            node.style.setProperty(`--overview-${name}-x`,`${x}%`);
            node.style.setProperty(`--overview-${name}-y`,`${100*(row+.5)/rows}%`);
          }
          node.style.setProperty('--view-scale','1');
        });
      }
    }};
}

if(typeof module!=='undefined')module.exports={VISUAL_SYMBOLS,visualSceneLayout,createVisualScene};
