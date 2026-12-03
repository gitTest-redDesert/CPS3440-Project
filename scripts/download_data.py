"""Download and verify the exact official dataset used in the report."""
from pathlib import Path
import hashlib, urllib.request
ROOT=Path(__file__).resolve().parents[1]
url='https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_1.zip'
expected='fe089b45523f9d4ac0ccd0e176a543d274e914ee5ae5bd384dbaafc7dc06ebfd'
target=ROOT/'data/raw/bts-2024-01.zip';target.parent.mkdir(parents=True,exist_ok=True)
if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==expected:
    print('Verified dataset already present.')
else:
    temporary=target.with_suffix('.part')
    request=urllib.request.Request(url,headers={'User-Agent':'CPS3440-Educational-Project/1.0'})
    with urllib.request.urlopen(request,timeout=120) as response,temporary.open('wb') as output:
        while block:=response.read(1024*1024):output.write(block)
    actual=hashlib.sha256(temporary.read_bytes()).hexdigest()
    if actual!=expected:raise RuntimeError(f'Checksum mismatch: {actual}. Source may have changed; do not use without review.')
    temporary.replace(target);print(f'Verified: {target}')
