import os
from pathlib import Path
from contextlib import closing
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title='PipelineIQ', layout='wide')
st.title('PipelineIQ')
st.caption('ETL monitoring and pipeline analytics')
colors = {'success': '#32916c', 'failed': '#ce5353', 'skipped': '#d1a34b'}
mode = st.sidebar.radio('Data source', ['PostgreSQL', 'CSV preview'])
st.sidebar.button('Refresh data')
audit = None
try:
    if mode == 'PostgreSQL':
        import psycopg2
        with closing(psycopg2.connect(os.environ['PIPELINE_DB'])) as conn:
            with conn.cursor() as cur:
                cur.execute('SELECT * FROM logs ORDER BY start_time, run_id')
                data = pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
                cur.execute('SELECT * FROM audit ORDER BY id DESC LIMIT 100')
                audit = pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
        st.sidebar.success('PostgreSQL connected')
    else:
        data = pd.read_csv(Path(__file__).resolve().parents[1] / 'data/dataset.csv')
        st.sidebar.info('Reading local CSV file')
except Exception as exc:
    st.error(f'Cannot load data: {exc}. Trigger the Airflow DAG or select CSV preview.')
    st.stop()

if data.empty:
    st.warning('No execution records found.')
    st.stop()
data['start_time'] = pd.to_datetime(data['start_time'])
st.caption('Historical logs include synthetic records. Reported volumes and durations are not measured application throughput or latency.')
st.sidebar.header('Filters')
pipelines = sorted(data.dag_id.unique(), key=lambda x: (len(x), x))
selected = st.sidebar.multiselect('Pipelines', pipelines, default=pipelines)
statuses = sorted(data.status.unique())
status = st.sidebar.multiselect('Status', statuses, default=statuses)
lo, hi = data.start_time.min().date(), data.start_time.max().date()
dates = st.sidebar.date_input('Date range', (lo, hi), min_value=lo, max_value=hi)
if not isinstance(dates, (tuple, list)) or len(dates) != 2:
    st.info('Select both a start and an end date.')
    st.stop()
d = data.loc[data.dag_id.isin(selected) & data.status.isin(status) & data.start_time.dt.date.between(dates[0], dates[1])].copy()
st.sidebar.caption(f'{len(d):,} of {len(data):,} records selected')

def chart(fig):
    fig.update_layout(template='plotly_white', margin=dict(l=20,r=20,t=45,b=20), font=dict(color='#263445'), legend_title_text='Status')
    st.plotly_chart(fig, use_container_width=True, theme=None)

summary, health, logs, history = st.tabs(['Overview', 'Pipeline health', 'Execution logs', 'Audit trail'])
with summary:
    cols = st.columns(4)
    metrics = [('Executions', f'{len(d):,}'), ('Success rate', f'{d.status.eq("success").mean():.1%}' if len(d) else '—'), ('Failures', f'{d.status.eq("failed").sum():,}'), ('Reported rows processed', f'{d.rows_processed.sum():,}')]
    for col, (label, value) in zip(cols, metrics):
        with col:
            with st.container(border=True):
                st.metric(label, value)
    if d.empty:
        st.info('No records match the current filters.')
    else:
        left, right = st.columns(2)
        with left:
            counts = d.status.value_counts().rename_axis('status').reset_index(name='count')
            chart(px.bar(counts, x='status', y='count', color='status', color_discrete_map=colors, title='Execution outcomes', labels={'status':'Status','count':'Executions'}))
        with right:
            chart(px.box(d, x='dag_id', y='duration_s', title='Duration by pipeline', color_discrete_sequence=['#507eb3'], labels={'dag_id':'Pipeline','duration_s':'Duration (seconds)'}))
        daily = d.groupby(d.start_time.dt.normalize()).agg(rows_processed=('rows_processed','sum')).reset_index()
        chart(px.line(daily, x='start_time', y='rows_processed', title='Daily reported processing volume', color_discrete_sequence=['#507eb3'], labels={'start_time':'Date','rows_processed':'Reported rows'}))
        st.caption('Changes in daily volume may reflect the distribution of generated records rather than real operational changes.')
with health:
    st.subheader('Pipeline health')
    if d.empty:
        st.info('No matching records.')
    else:
        p = d.assign(failed=d.status.eq('failed'), successful=d.status.eq('success')).groupby('dag_id').agg(executions=('run_id','size'), failures=('failed','sum'), successes=('successful','sum'), avg_duration_s=('duration_s','mean')).reset_index()
        p['failure_rate_pct'] = 100*p.failures/p.executions
        p['success_rate_pct'] = 100*p.successes/p.executions
        p = p.sort_values('failure_rate_pct', ascending=False)
        chart(px.bar(p, x='dag_id', y='failure_rate_pct', title='Failure rate by pipeline', color_discrete_sequence=['#ce5353'], labels={'dag_id':'Pipeline','failure_rate_pct':'Failure rate (%)'}))
        st.dataframe(p.round(2), hide_index=True, use_container_width=True)
        trend = d.assign(failed=d.status.eq('failed')).groupby(d.start_time.dt.normalize()).agg(failures=('failed','sum'), executions=('run_id','size')).reset_index()
        trend['failure_rate_pct'] = 100*trend.failures/trend.executions
        chart(px.line(trend, x='start_time', y='failure_rate_pct', title='Daily failure rate', color_discrete_sequence=['#ce5353'], labels={'start_time':'Date','failure_rate_pct':'Failure rate (%)'}))
        st.caption('Rates are calculated for the selected records; selecting only failed records produces a 100% failure rate.')
with logs:
    st.subheader('Failure alerts')
    failed = d[d.status.eq('failed')].sort_values('start_time', ascending=False)
    st.dataframe(failed, hide_index=True, use_container_width=True)
    st.subheader('Execution logs')
    query = st.text_input('Search run ID or task ID').strip()
    visible = d
    if query:
        visible = d[d.run_id.astype(str).str.contains(query, case=False, regex=False) | d.task_id.astype(str).str.contains(query, case=False, regex=False)]
    st.dataframe(visible, hide_index=True, use_container_width=True)
    st.download_button('Download filtered logs', visible.to_csv(index=False), 'filtered_logs.csv', 'text/csv')
with history:
    st.subheader('Ingestion audit trail')
    st.caption('Source, content hash, ingestion time and record validation counts. Audit entries are independent of historical log filters.')
    if audit is None:
        st.info('Select PostgreSQL to view the ingestion audit trail.')
    else:
        st.dataframe(audit, hide_index=True, use_container_width=True)
        st.download_button('Download audit trail', audit.to_csv(index=False), 'ingestion_audit.csv', 'text/csv')
