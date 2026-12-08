import re, sys, json
from collections import Counter

path = r"C:\Users\s2004\Desktop\kalos-tracker-ghpages\index.html"
args = sys.argv[1:]
game_filter = None
show_all = "--all" in args
for a in args:
    if a.startswith("--game="):
        game_filter = a.split("=",1)[1].strip().lower()

text = open(path, encoding="utf-8").read()

def extract_array(name):
    m = re.search(rf"const {re.escape(name)}\s*=\s*\[", text)
    if not m:
        return None
    i = m.end()-1
    depth=0
    start=i
    in_str=False
    esc=False
    quote=''
    while i < len(text):
        ch=text[i]
        if in_str:
            if esc:
                esc=False
            elif ch=='\\':
                esc=True
            elif ch==quote:
                in_str=False
        else:
            if ch in ('"', "'", '`'):
                in_str=True; quote=ch
            elif ch=='[':
                depth+=1
            elif ch==']':
                depth-=1
                if depth==0:
                    return text[start:i+1]
        i+=1
    return None

issues=[]
warnings=[]
summary=[]

games = [
    ("POKEDEX_X","LOCATIONS_X","TMS_HMS_X","pokemon-x"),
    ("POKEDEX_EMERALD","LOCATIONS_EMERALD","TMS_HMS_EMERALD","emerald"),
]

for pname,lname,tname,gkey in games:
    if game_filter and game_filter not in gkey:
        continue
    raw=extract_array(lname)
    if not raw:
        issues.append(f'{lname}: not found')
        continue
    loc_ids=re.findall(r'''["']?id["']?\s*:\s*["']([^"']+)["']\s*,\s*["']?num["']?''', raw)
    loc_ids=[x for x in loc_ids if not x.startswith(('i-','er-','tm-','hm-','mega-'))]
    dup=[k for k,v in Counter(loc_ids).items() if v>1]
    if dup: issues.append(f'{lname}: duplicate location ids {dup[:10]}')
    item_ids=re.findall(r'''["']?id["']?\s*:\s*["'](i-[^"']+|er-[^"']+)["']''', raw)
    dup_items=[k for k,v in Counter(item_ids).items() if v>1]
    if dup_items: issues.append(f'{lname}: duplicate item ids {dup_items[:10]}')

    loc_starts=list(re.finditer(r'''{["']?id["']?\s*:\s*["']([^"']+)["']\s*,\s*["']?num["']?''', raw))
    low=[]
    for idx,ms in enumerate(loc_starts):
        loc_id=ms.group(1)
        if loc_id.startswith(('i-','er-')): continue
        s=ms.start()
        e=loc_starts[idx+1].start() if idx+1 < len(loc_starts) else len(raw)
        block=raw[s:e]
        item_count=len(re.findall(r'''["']?id["']?\s*:\s*["'](i-|er-)''', block))
        mon_count=len(re.findall(r'''["']?id["']?\s*:\s*(\d+)\s*,\s*["']?name["']?''', block))
        loc_name_m=re.search(r'''["']?name["']?\s*:\s*["']([^"']+)["']''', block)
        loc_name=loc_name_m.group(1) if loc_name_m else loc_id
        if item_count==0 and mon_count==0:
            warnings.append(f'{lname}:{loc_id} ({loc_name}) has 0 items and 0 mons')
            low.append((loc_name,item_count,mon_count,'EMPTY'))
        elif item_count==0:
            warnings.append(f'{lname}:{loc_id} ({loc_name}) has 0 items')
            low.append((loc_name,item_count,mon_count,'NO_ITEMS'))
        elif item_count < 5 and any(k in loc_name.lower() for k in ['ciudad','pueblo','villa','city','town']):
            warnings.append(f'{lname}:{loc_id} ({loc_name}) has only {item_count} items (review)')
            low.append((loc_name,item_count,mon_count,'LOW_CITY'))

    praw=extract_array(pname)
    lraw=raw
    dex_ids=set()
    missing=[]
    if praw:
        dex_ids=set(int(x) for x in re.findall(r'''["']?id["']?\s*:\s*(\d+)''', praw))
        loc_mon_ids=set(int(x) for x in re.findall(r'''["']?id["']?\s*:\s*(\d+)\s*,\s*["']?name["']?''', lraw))
        missing=sorted(loc_mon_ids-dex_ids)
        if missing:
            issues.append(f'{pname}: missing mon ids referenced by locations ({len(missing)}) {missing[:15]}')
    traw=extract_array(tname)
    tm_count=0
    if traw:
        tm_count=len(re.findall(r'''["']?id["']?\s*:\s*["'](TM|MO|HM)''', traw))
        if tm_count==0:
            tm_count=len(re.findall(r'''\[\s*["'](MT|MO|TM|HM)\d+["']''', traw))

    summary.append({
        'game': gkey, 'locations': len(loc_ids), 'items': len(item_ids),
        'pokedex': len(dex_ids), 'missingMons': len(missing), 'tms': tm_count,
        'low': low
    })

print('== Tracker validation ==')
for s in summary:
    print(f"[{s['game']}] locations={s['locations']} items={s['items']} pokedex={s['pokedex']} tms={s['tms']} missingMons={s['missingMons']}")
    for name,ic,mc,kind in s['low']:
        print(f"  - {kind}: {name} (items={ic}, mons={mc})")

print('\nISSUES:')
if issues:
    for i in issues: print('-',i)
else:
    print('- none')

print('\nWARNINGS:')
if warnings:
    for w in warnings[:60]: print('-',w)
    if len(warnings)>60: print(f'  ... +{len(warnings)-60} more')
else:
    print('- none')

print(f'\nTotals: {len(issues)} issues, {len(warnings)} warnings')
sys.exit(1 if issues else 0)
