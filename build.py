import json
r=lambda f:open(f,encoding='utf-8').read()
db={k:json.loads(r(f'data/{k}.json')) for k in ['heroes','items','counters']}
db={'heroes':db['heroes']['heroes'],'items':db['items']['items'],'counters':db['counters']}
open('index.html','w',encoding='utf-8').write(r('src/app.html').replace('/*DB*/',json.dumps(db)).replace('/*ENGINE*/',r('src/engine.js')))
