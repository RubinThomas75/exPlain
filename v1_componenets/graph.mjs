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

function mountExplanation(plan) {
  const svg = document.querySelector('svg');
  const create = (tag, attrs, body) => {
    const item = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [key, value] of Object.entries(attrs)) item.setAttribute(key, value);
    if (body) item.textContent = body;
    svg.append(item);
    return item;
  };
  const points = visualSceneLayout(plan).wide.map(([x, y]) => [140 + x, 125 + y * .90]);
  document.querySelector('h1').textContent = plan.title;
  const detail = document.querySelector('p');
  const edges = plan.links.map(({from, to, status}) => {
    const [x, y] = points[from - 1], [endX, endY] = points[to - 1];
    const angle = Math.atan2(endY - y, endX - x);
    const dx = Math.cos(angle) * 42, dy = Math.sin(angle) * 42;
    const marker = {'marker-end':'url(#arrow)', class:'connector'};
    const line = endX - x > 300 && y > endY
      ? create('path', {...marker, d:`M ${x + 42} ${y} H ${endX + 65} V ${endY} H ${endX + 42}`})
      : create('line', {...marker, x1:x+dx, y1:y+dy, x2:endX-dx, y2:endY-dy});
    if (status === 'proposed') line.setAttribute('stroke-dasharray', '7 6');
    const packet = create('circle', {r:6, class:'packet'});
    return {line, packet, length:line.getTotalLength(), from, to};
  });
  const nodes = plan.beats.map((beat, i) => {
    const [x, y] = points[i];
    const group = create('g', {transform:'translate('+x+' '+y+')'});
    group.append(create('circle', {r:34}));
    const symbol = create('g', {transform:'translate(-23 -23) scale(.64)', class:'symbol'});
    symbol.innerHTML = VISUAL_SYMBOLS[beat.symbol] || VISUAL_SYMBOLS.process;
    group.append(symbol);
    group.append(create('text', {y:66}, beat.label));
    return group;
  });
  const starts = plan.beats.map(beat => beat.start);
  const transition = 0.9;
  const ease = value => {
    const t = Math.max(0, Math.min(value, 1));
    return t * t * (3 - 2 * t);
  };
  return seconds => {
    const index = Math.max(0, starts.findLastIndex(start => start <= seconds));
    const elapsed = seconds - starts[index];
    const reveal = ease(elapsed / transition);
    const focus = ease((elapsed - 0.5) / 0.4);
    nodes.forEach((node, i) => {
      node.style.opacity = i > index ? 0.16 : i === index ? 0.16 + 0.84 * reveal : 1;
      const strength = i === index ? focus : i === index - 1 ? 1 - reveal : 0;
      node.style.setProperty('--focus', (100 * strength) + '%');
    });
    edges.forEach(({line, packet, length, from, to}) => {
      const arrives = Math.max(from, to) === index + 1;
      const strength = arrives ? reveal : Math.max(from, to) <= index ? 1 : 0;
      line.style.opacity = 0.16 + 0.84 * strength;
      const position = line.getPointAtLength(length * reveal);
      packet.setAttribute('cx', position.x);
      packet.setAttribute('cy', position.y);
      packet.style.opacity = arrives ? Math.sin(Math.PI * reveal) : 0;
    });
    const previous = Math.max(0, index - 1);
    detail.textContent = plan.beats[elapsed < 0.18 ? previous : index].detail;
    detail.style.opacity = index === 0 ? reveal : Math.max(0, Math.min(1, Math.abs(elapsed - 0.18) / 0.18));
  };
}

export { mountExplanation, visualSceneLayout, VISUAL_SYMBOLS };
