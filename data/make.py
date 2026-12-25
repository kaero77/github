import json
# name|role|heal spirit bullet cc shield mobility tank (0-9)
H="""Abrams|frontline|8 2 3 7 0 3 8
Bebop|support|0 6 2 8 0 2 4
Billy|frontline|5 3 4 7 0 4 7
Dynamo|support|5 4 0 9 0 2 4
Grey Talon|carry|0 7 6 3 0 3 0
Haze|carry|1 1 9 4 0 5 0
Infernus|carry|6 6 7 3 0 3 2
Ivy|support|6 3 4 6 3 6 2
Kelvin|support|6 4 1 5 4 5 7
Lady Geist|caster|7 8 2 1 0 0 4
Lash|caster|0 7 1 7 0 9 3
McGinnis|support|5 3 7 4 0 0 3
Mina|caster|5 8 2 2 0 7 0
Mo & Krill|frontline|8 3 2 7 0 4 8
Paradox|caster|0 5 5 6 0 4 0
Pocket|caster|0 9 0 1 0 8 0
Seven|carry|0 8 5 5 0 3 2
Shiv|frontline|6 5 4 0 0 7 7
Vindicta|carry|0 4 9 2 0 7 0
Viscous|frontline|4 5 1 6 3 5 8
Warden|frontline|6 4 6 6 4 3 6
Wraith|carry|0 4 8 5 0 5 0
Yamato|frontline|6 6 4 4 0 7 6"""
T="heal spirit bullet cc shield mobility tank".split()
# name|cost|category|scope(team/self)|buyer roles|tags|why
I="""Healbane|1600|vitality|team|carry caster frontline|heal:.7|Cuts enemy healing when your damage lands. Cheapest early answer to sustain.
Toxic Bullets|3200|weapon|team|carry|heal:.75|Bullet-applied healing reduction for players who shoot a lot.
Decay|3200|spirit|team|caster support|heal:.65|Targeted damage over time that suppresses a diver's healing.
Spirit Burn|6400|spirit|team|caster|heal:.85 tank:.4|Sustained spirit damage that punishes high-health healers.
Inhibitor|6400|vitality|team|carry|heal:.6 bullet:.35 spirit:.35|Weakens a fed target's damage and healing.
Spirit Shielding|800|vitality|self|carry support caster frontline|spirit:.3|A cheap buffer against early ability burst.
Spirit Resilience|3200|vitality|self|carry support caster frontline|spirit:.6|Steady spirit resist against repeated ability damage.
Spellbreaker|6400|vitality|self|carry frontline caster|spirit:.8 cc:.3|Blunts large spirit burst.
Bullet Resilience|3200|vitality|self|carry support caster frontline|bullet:.6|Steady bullet resist against gun carries.
Return Fire|1600|vitality|self|frontline|bullet:.35|Punishes gunners who keep shooting your front line.
Metal Skin|3200|vitality|self|frontline support caster|bullet:.75|Activate to ignore a gun carry's burst window.
Plated Armor|6400|vitality|self|frontline carry|bullet:.8|Late defence against sustained gunfire.
Debuff Reducer|1600|vitality|self|carry support caster frontline|cc:.45|Shortens stuns and slows before you can afford a cleanse.
Dispel Magic|3200|vitality|self|carry caster|cc:.5 spirit:.25|Activate to strip removable debuffs.
Counterspell|3200|vitality|self|carry support caster frontline|cc:.65 spirit:.4|A timed parry that stops a key ability.
Unstoppable|6400|vitality|self|carry frontline|cc:.95|Blocks crowd control while you commit to a fight.
Slowing Hex|1600|spirit|team|support caster frontline|mobility:.7|Suppresses dashes and movement abilities.
Knockdown|3200|spirit|team|support frontline caster|mobility:.65|Drops airborne heroes and interrupts some channels.
Silencer|6400|spirit|team|caster support|mobility:.5 spirit:.5 shield:.2|Denies ability use on a slippery caster.
Spirit Shredder Bullets|1600|weapon|team|carry|tank:.45|Lowers spirit resist so your casters break tanks.
Escalating Exposure|6400|spirit|team|caster|tank:.75|Stacking spirit resist shred for long fights."""
heroes=[]
for l in H.split("\n"):
    n,r,v=l.split("|")
    heroes.append({"id":n.lower().replace(" & ","_").replace(" ","_"),"name":n,"role":r,"threats":{t:int(x)/10 for t,x in zip(T,v.split()) if x!="0"}})
items=[]
for l in I.split("\n"):
    n,c,cat,sc,b,tg,why=l.split("|")
    items.append({"id":n.lower().replace(" ","_"),"name":n,"cost":int(c),"category":cat,"scope":sc,"buyers":b.split(),"counter_tags":{k:float(v) for k,v in (x.split(":") for x in tg.split())},"threat_tags":{},"why":why,"verified":False})

# what an ENEMY item adds to their threat profile
E={"healbane":{},"metal_skin":{"tank":.3},"plated_armor":{"tank":.4},"spirit_resilience":{"tank":.2},"bullet_resilience":{"tank":.2},"unstoppable":{"tank":.2},"knockdown":{"cc":.4},"silencer":{"cc":.4},"slowing_hex":{"cc":.2}}
for i in items: i["threat_tags"]=E.get(i["id"],{})
for n,cat,c,tg in [("Leech","vitality",6400,{"heal":.6}),("Siphon Bullets","vitality",6400,{"heal":.4,"tank":.3}),("Restorative Shot","weapon",800,{"heal":.2})]:
    items.append({"id":n.lower().replace(" ","_"),"name":n,"cost":c,"category":cat,"scope":"self","buyers":[],"counter_tags":{},"threat_tags":tg,"why":"","verified":False})
def dump(f,d): json.dump(d,open("data/"+f,"w"),indent=1)
v={"schema_version":1,"data_version":"seed-2026-12-26"}
dump("heroes.json",{**v,"heroes":heroes}); dump("items.json",{**v,"items":items})
dump("counters.json",{**v,"threats":{"heal":"Healing and lifesteal","spirit":"Spirit burst","bullet":"Weapon damage","cc":"Stuns and control","shield":"Shields and barriers","mobility":"Mobility and escapes","tank":"Tankiness"},"weights":{"enemy_item":0.35,"fed":1.5,"saturation":3.5}})
dump("patch_metadata.json",{**v,"game_build":None,"source_url":None,"applied_at":None,"history":[],"notes":"Hand-written seed. Ratings are judgement calls; costs unverified. Christmas Broker items excluded."})
