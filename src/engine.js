function analyze(db,s){
  const H=Object.fromEntries(db.heroes.map(h=>[h.id,h])),I=Object.fromEntries(db.items.map(i=>[i.id,i])),W=db.counters.weights;
  const names=db.counters.threats, team=[s.me,...s.allies].filter(p=>p.hero);
  const threats=Object.keys(names).map(t=>{
    const src=[];
    for(const e of s.enemies){ if(!e.hero)continue;
      let v=(H[e.hero].threats[t]||0); if(v&&e.fed)v*=W.fed;
      if(v>=.4)src.push(H[e.hero].name);
      let extra=0; for(const id of e.items){const x=I[id]?.threat_tags[t]; if(x){extra+=x*W.enemy_item;src.push(I[id].name)}}
      e['_'+t]=v+extra; }
    const raw=s.enemies.reduce((a,e)=>a+(e.hero?e['_'+t]:0),0);
    // coverage: team debuffs count from anyone, self defences only protect their owner
    let openTeam=1,openMe=1; const by=[];
    for(const p of team) for(const id of new Set(p.items)){const it=I[id],eff=it?.counter_tags[t]; if(!eff)continue;
      by.push(H[p.hero].name+': '+it.name);
      if(it.scope==='team')openTeam*=1-eff;
      if(it.scope==='team'||p===s.me)openMe*=1-eff;}
    const answered=team.filter(p=>p.items.some(id=>I[id]?.counter_tags[t])).length;
    return {id:t,name:names[t],severity:Math.min(1,raw/W.saturation),src:[...new Set(src)],by,openTeam,openMe,answered};
  }).filter(t=>t.severity>=.2).sort((a,b)=>b.severity-a.severity);

  const picks=[];
  for(const it of db.items){
    if(!Object.keys(it.counter_tags).length||s.me.items.includes(it.id))continue;
    const fits=p=>p.hero&&!p.items.includes(it.id)&&it.buyers.includes(H[p.hero].role);
    let score=0,best=null,bestPart=0;
    for(const t of threats){const eff=it.counter_tags[t.id]; if(!eff)continue;
      const part=t.severity*eff*(it.scope==='team'?t.openTeam:t.openMe); score+=part;
      if(part>bestPart){bestPart=part;best=t}}
    if(!best)continue;
    let who='You', fit=1;
    if(!fits(s.me)){
      if(it.scope==='team'){const a=s.allies.find(fits); if(a)who=H[a.hero].name; else fit=.5;}
      else {fit=.4;}
    }
    if(it.scope==='self'&&fit<1)continue;
    score*=fit*(it.cost>=6400?.8:1);
    const priority=bestPart>=.4?'Critical':bestPart>=.15?'Situational':'Luxury';
    picks.push({...it,score,priority,who,counters:best.src.join(', ')||best.name,threat:best.name,threatId:best.id});
  }
  picks.sort((a,b)=>b.score-a.score||a.cost-b.cost);
  return {threats,picks};
}
if(typeof module!=='undefined')module.exports=analyze;
