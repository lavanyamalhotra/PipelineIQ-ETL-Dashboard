from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
from etl import transform
root=Path(__file__).resolve().parents[1]
d,bad=transform(pd.read_csv(root/'data/dataset.csv'))
out=root/'reports/charts'; out.mkdir(parents=True,exist_ok=True)
for name,series,kind,title in [('status',d.status.value_counts(),'bar','Execution outcomes'),('daily_volume',d.groupby(d.start_time.dt.date).rows_processed.sum(),'line','Daily reported processing volume'),('duration',d.groupby('dag_id').duration_s.median(),'bar','Median duration by pipeline (seconds)')]:
    fig,ax=plt.subplots(figsize=(9,3.5)); series.plot(kind=kind,ax=ax); ax.set_title(title); ax.set_xlabel(''); fig.tight_layout(); fig.savefig(out/f'{name}.png',dpi=140); plt.close(fig)
metrics={'records':len(d),'rejected':len(bad),'pipelines':d.dag_id.nunique(),'status':d.status.value_counts().to_dict(),'mean_duration_s':float(d.duration_s.mean()),'rows_processed':int(d.rows_processed.sum())}
(root/'reports/metrics.json').write_text(json.dumps(metrics,indent=2)); print(metrics)
