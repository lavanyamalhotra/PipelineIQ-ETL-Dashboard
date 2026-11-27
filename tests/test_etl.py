import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from etl import extract,transform
ROOT=Path(__file__).resolve().parents[1]
def test_full():
    d,h=extract(ROOT/'data/dataset.csv'); clean,bad=transform(d); assert len(clean)==5000 and bad.empty and len(h)==64
    assert clean.status.eq('failed').sum()==150
    assert clean.start_time.is_monotonic_increasing
def test_invalid():
    d=pd.read_csv(ROOT/'data/dataset.csv').head(3); d.loc[0,'duration_s']=-1; d.loc[1,'status']='unknown'; clean,bad=transform(d); assert len(clean)==1 and len(bad)==2
def test_duplicates():
    d=pd.read_csv(ROOT/'data/dataset.csv').head(2); d.loc[1,'run_id']=d.loc[0,'run_id']; clean,bad=transform(d); assert clean.empty and len(bad)==2
