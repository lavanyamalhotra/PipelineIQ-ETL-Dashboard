from pathlib import Path
import pandas as pd
import hashlib
import io
import json
import urllib.request
import os
COLS='run_id dag_id task_id start_time duration_s rows_processed errors_count status'.split()
def extract(source):
    if str(source).startswith(('http://','https://')):
        with urllib.request.urlopen(source,timeout=20) as response: raw=response.read(20_000_001)
        if len(raw)>20_000_000: raise ValueError('Source too large')
        frame=pd.DataFrame(json.loads(raw))
    else:
        raw=Path(source).read_bytes(); frame=pd.read_csv(io.BytesIO(raw))
    return frame,hashlib.sha256(raw).hexdigest()
def transform(frame):
    if set(frame.columns)!=set(COLS): raise ValueError('Unexpected schema')
    d=frame[COLS].copy()
    for c in ['run_id','dag_id','task_id','status']:
        d[c]=d[c].astype('string').str.strip()
    d.status=d.status.str.lower()
    d.start_time=pd.to_datetime(d.start_time,format='%Y-%m-%d %H:%M:%S',errors='coerce')
    for c in ['duration_s','rows_processed','errors_count']: d[c]=pd.to_numeric(d[c],errors='coerce')
    valid=d.notna().all(axis=1)&d.status.isin(['success','failed','skipped'])
    for c in ['duration_s','rows_processed','errors_count']: valid &= (d[c]>=0)&(d[c]%1==0)
    for c in ['run_id','dag_id','task_id']: valid &= d[c].str.len().gt(0).fillna(False)
    valid &= ~d.run_id.duplicated(keep=False)
    return d.loc[valid].sort_values('start_time'),frame.loc[~valid].copy()
def run(source):
    import psycopg2
    from psycopg2.extras import execute_values
    frame,digest=extract(source); clean,rejected=transform(frame)
    with psycopg2.connect(os.environ['PIPELINE_DB']) as conn:
        with conn.cursor() as cur:
            cur.execute('CREATE TABLE IF NOT EXISTS logs (run_id text PRIMARY KEY, dag_id text NOT NULL, task_id text NOT NULL, start_time timestamp NOT NULL, duration_s bigint NOT NULL, rows_processed bigint NOT NULL, errors_count bigint NOT NULL, status text NOT NULL)')
            cur.execute('CREATE TABLE IF NOT EXISTS audit (id bigserial PRIMARY KEY, source text, sha256 text, loaded_at timestamptz DEFAULT now(), accepted integer, rejected integer)')
            values=[(r.run_id,r.dag_id,r.task_id,r.start_time.to_pydatetime(),int(r.duration_s),int(r.rows_processed),int(r.errors_count),r.status) for r in clean.itertuples(index=False)]
            if values: execute_values(cur,'INSERT INTO logs VALUES %s ON CONFLICT (run_id) DO UPDATE SET dag_id=EXCLUDED.dag_id,task_id=EXCLUDED.task_id,start_time=EXCLUDED.start_time,duration_s=EXCLUDED.duration_s,rows_processed=EXCLUDED.rows_processed,errors_count=EXCLUDED.errors_count,status=EXCLUDED.status',values)
            cur.execute('INSERT INTO audit(source,sha256,accepted,rejected) VALUES (%s,%s,%s,%s)',(str(source),digest,len(clean),len(rejected)))
    return {'accepted':len(clean),'rejected':len(rejected)}
if __name__=='__main__':
    import sys
    print(run(sys.argv[1]))
