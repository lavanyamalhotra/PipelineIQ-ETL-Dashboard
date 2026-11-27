from pathlib import Path
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def generate():
    rng=np.random.default_rng(70)
    base=pd.read_csv(ROOT/'data/original_dataset.csv')
    n=4500
    times=pd.date_range(pd.Timestamp(base.start_time.max())+pd.Timedelta(minutes=1),pd.Timestamp(base.start_time.min())+pd.Timedelta(days=60)-pd.Timedelta(seconds=1),periods=n).floor('s')
    status=np.array(['success']*n,dtype=object); status[rng.choice(n,128,replace=False)]='failed'
    dag=rng.integers(1,11,n); rows=np.clip(rng.lognormal(11.8,.75,n)*(0.6+dag/10),1000,500000).astype(int)
    duration=np.clip(30+rows/180+rng.normal(0,100,n),20,3600).astype(int)
    errors=np.where(status=='failed',rng.integers(1,50,n),0)
    new=pd.DataFrame(dict(run_id=[f'RUN{i:05d}' for i in range(501,5001)],dag_id=[f'dag_{i}' for i in dag],task_id=[f'task_{i}' for i in rng.integers(1,6,n)],start_time=times.strftime('%Y-%m-%d %H:%M:%S'),duration_s=duration,rows_processed=rows,errors_count=errors,status=status))
    combined=pd.concat([base,new],ignore_index=True).sort_values('start_time')
    new.to_csv(ROOT/'data/additional_4500.csv',index=False); combined.to_csv(ROOT/'data/dataset.csv',index=False)
    dictionary=pd.read_csv(ROOT/'data/original_dictionary.csv'); dictionary['data_type']=['string','string','string','datetime','integer','integer','integer','string']; dictionary['description_fill_in']=['Unique execution log identifier','Source pipeline identifier','Source task identifier','Execution start timestamp (timezone unspecified)','Execution duration in seconds','Reported processed row count','Reported row-level errors; independent of execution status','Execution outcome: success, failed or skipped']; dictionary.to_csv(ROOT/'data/data_dictionary.csv',index=False)
    return combined
if __name__=='__main__': print(generate().status.value_counts())
