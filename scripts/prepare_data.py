"""Prepare the official BTS January 2024 reporting-carrier file without external packages."""
import csv, io, json, zipfile, hashlib, math, gzip
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'data/raw/bts-2024-01.zip'
output=ROOT/'data'; output.mkdir(parents=True,exist_ok=True)
counts=Counter(); origins=Counter(); rows=[]; nyc=[]; seen=set()
def num(x):
    try: return float(x)
    except (ValueError,TypeError): return float('nan')
def hhmm(x):
    try:
        n=int(x)
        if n==2400:return 1440
        h,m=divmod(n,100)
        return h*60+m if 0<=h<24 and 0<=m<60 else float('nan')
    except (ValueError,TypeError):return float('nan')
with zipfile.ZipFile(src) as z:
    name=next(n for n in z.namelist() if n.endswith('.csv'))
    readme=next(n for n in z.namelist() if n.endswith('.html'))
    (ROOT/'data/source-readme.html').write_bytes(z.read(readme))
    reader=csv.DictReader(io.TextIOWrapper(z.open(name),encoding='utf-8-sig',newline=''))
    for rownum,r in enumerate(reader,2):
        counts['raw']+=1
        if num(r['Cancelled'])!=0:counts['cancelled']+=1;continue
        if num(r['Diverted'])!=0:counts['diverted']+=1;continue
        scheduled=hhmm(r['CRSDepTime']); delay=num(r['DepDelay']); service=num(r['TaxiOut'])
        if not all(math.isfinite(x) for x in (scheduled,delay,service)) or service<=0 or not r['DepTime']:
            counts['missing_or_invalid']+=1;continue
        if not r['Origin'] or not r['Dest'] or not r['Reporting_Airline']:
            counts['missing_identity']+=1;continue
        key=(r['FlightDate'],r['Reporting_Airline'],r['Flight_Number_Reporting_Airline'],r['Origin'],r['Dest'],r['CRSDepTime'])
        if key in seen:counts['duplicates']+=1;continue
        seen.add(key)
        # Actual local gate departure expressed relative to the scheduled date.
        # Signed delay preserves midnight rollovers, including early departures.
        ready=scheduled+delay
        job={'id':rownum,'date':r['FlightDate'],'origin':r['Origin'],'dest':r['Dest'],
             'carrier':r['Reporting_Airline'],'flight':r['Flight_Number_Reporting_Airline'],
             'scheduled':scheduled,'ready':ready,'service':service,'delay':delay,'priority':max(0,delay)}
        rows.append(job);origins[job['origin']]+=1
        if job['origin'] in ('JFK','LGA','EWR'):nyc.append(job)
rows.sort(key=lambda j:(j['date'],j['origin'],j['ready'],j['id']))
nyc.sort(key=lambda j:(j['date'],j['origin'],j['ready'],j['id']))
counts['eligible']=len(rows);counts['nyc']=len(nyc)
metadata={'title':'BTS Reporting Carrier On-Time Performance, January 2024',
 'source':'https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_1.zip',
 'dictionary':'https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ',
 'zip_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
 'counts':dict(counts),'airports':len(origins),'nyc_origins':{a:origins[a] for a in ('JFK','LGA','EWR')},
 'date_start':min(j['date'] for j in rows),'date_end':max(j['date'] for j in rows),
 'scenarios':len(set((j['date'],j['origin']) for j in rows)),
 'nyc_scenarios':len(set((j['date'],j['origin']) for j in nyc)),
 'source_csv':name,'release_rule':'CRSDepTime converted to minutes + signed DepDelay',
 'service_rule':'Observed TaxiOut minutes used as a proxy for service demand',
 'priority_rule':'Higher max(0, DepDelay) first; ties by readiness then source row ID'}
with gzip.open(output/'flights.json.gz','wt',encoding='utf-8') as handle:
    json.dump(rows,handle,separators=(',',':'))
(output/'nyc-flights.json').write_text(json.dumps(nyc,separators=(',',':')),encoding='utf-8')
for p in [output/'metadata.json']:p.write_text(json.dumps(metadata,indent=2),encoding='utf-8')
with (output/'nyc-flights.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.DictWriter(f,fieldnames=list(nyc[0]));writer.writeheader();writer.writerows(nyc)
print(json.dumps(metadata,indent=2))