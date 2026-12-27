"""python tools/cast/make.py [ids...]  builds golfers into public/cast and rewrites the list the game reads"""
import sys, importlib, json, re, os; from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
MODS = ['stars', 'humans', 'animals', 'robots', 'odd']
def one(a):
    import traceback; m, i = a; f = importlib.import_module(m).ALL[i]
    try: s = f().build().save(); h = s.H[2]; return dict(s.meta, head=round(float((h + .215) * s.k), 3))
    except Exception: traceback.print_exc(); return dict(id=f.__name__, bad=1)
if __name__ == '__main__':
    want = sys.argv[1:]; jobs = []
    for m in MODS:
        if not os.path.exists(os.path.join(os.path.dirname(__file__), m + '.py')): continue
        for i, f in enumerate(importlib.import_module(m).ALL):
            if not want or f.__name__ in want: jobs.append((m, i))
    with ProcessPoolExecutor(2) as ex: out = list(ex.map(one, jobs))
    fn = 'tools/cast/list.json'; L = json.load(open(fn)) if os.path.exists(fn) else {}
    for o in out:
        if not o.get('bad'): L[o['id']] = o
    order = [f.__name__ for m in MODS if os.path.exists(os.path.join(os.path.dirname(__file__), m + '.py')) for f in importlib.import_module(m).ALL]; L = {k: L[k] for k in order if k in L}; json.dump(L, open(fn, 'w'), indent=0)
    open('src/sim/cast.ts', 'w').write("/** Everyone you can play as, built by tools/cast. The order is what travels over the network, so only ever add to the end of a group with care: an old page and a new page must agree. */\nexport interface Golf { id: string; name: string; col: string; head: number; line: string; kind: 'human' | 'animal' | 'robot' | 'odd'; }\nexport const CAST: Golf[] = [\n" + ''.join("  { id: %s, name: %s, col: '%s', head: %s, line: %s, kind: '%s' },\n" % (json.dumps(o['id']), json.dumps(o['name']), o['col'], o['head'], json.dumps(o['line']), o['kind']) for o in L.values()) + "];\n/** any number off the network becomes a golfer who exists */\nexport const golfer = (v: any) => { v = Math.floor(Number(v)); return v > 0 && v < CAST.length ? v : 0; };\n")
