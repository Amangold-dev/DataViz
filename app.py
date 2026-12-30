import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title='DataViz Dashboard', page_icon='📊', layout='wide')
st.title('📊 Data Visualization Dashboard')
st.write('Upload a dataset and explore it with interactive charts.')

uploaded = st.sidebar.file_uploader('Upload CSV or Excel', type=['csv', 'xlsx'])
if uploaded is None:
    st.info('Upload a file or select the sample dataset in the sidebar.')
    if not st.sidebar.checkbox('Use sample dataset'):
        st.stop()
    from pathlib import Path
    source = Path(__file__).with_name('sample_data.csv')
else:
    source = uploaded
try:
    df = pd.read_excel(source) if uploaded is not None and uploaded.name.lower().endswith('.xlsx') else pd.read_csv(source)
except Exception as exc:
    st.error(f'Unable to read file: {exc}')
    st.stop()
if df.empty or not len(df.columns):
    st.warning('The dataset is empty.')
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric('Total rows', len(df))
c2.metric('Total columns', len(df.columns))
c3.metric('Missing values', int(df.isna().sum().sum()))

filtered = df.copy()
filter_col = st.sidebar.selectbox('Filter column', [None] + list(df.columns), format_func=lambda x: 'No filter' if x is None else str(x))
if filter_col is not None:
    values = df[filter_col].dropna().unique().tolist()
    chosen = st.sidebar.multiselect('Select values', values)
    if chosen:
        filtered = df[df[filter_col].isin(chosen)]

preview, summary, charts = st.tabs(['Data preview', 'Statistics', 'Visualizations'])
with preview:
    st.dataframe(filtered, use_container_width=True)
    st.caption(f'Showing {len(filtered)} rows')
    st.download_button('Download filtered CSV', filtered.to_csv(index=False).encode('utf-8'), 'filtered_data.csv', 'text/csv')
with summary:
    if filtered.empty:
        st.warning('No matching rows.')
    else:
        st.dataframe(filtered.describe(include='all').T, use_container_width=True)
    st.subheader('Missing values by column')
    st.dataframe(filtered.isna().sum().rename('Missing values'))
with charts:
    numeric = filtered.select_dtypes(include='number').columns.tolist()
    columns = filtered.columns.tolist()
    kind = st.selectbox('Chart type', ['Bar', 'Line', 'Pie', 'Scatter', 'Histogram', 'Box', 'Correlation heatmap'])
    if filtered.empty:
        st.warning('No matching rows.')
    elif not numeric:
        st.warning('These charts require at least one numeric column.')
    else:
        fig = None
        if kind == 'Correlation heatmap':
            if len(numeric) < 2:
                st.warning('Select a dataset with at least two numeric columns.')
            else:
                fig = px.imshow(filtered[numeric].corr(), text_auto='.2f', zmin=-1, zmax=1, color_continuous_scale='RdBu_r')
        elif kind == 'Histogram':
            x = st.selectbox('Numeric column', numeric)
            fig = px.histogram(filtered, x=x)
        elif kind == 'Box':
            y = st.selectbox('Numeric column', numeric)
            fig = px.box(filtered, y=y)
        else:
            x = st.selectbox('X axis / category', numeric if kind == 'Scatter' else columns)
            y = st.selectbox('Y axis / value', numeric)
            if kind == 'Bar':
                fig = px.bar(filtered, x=x, y=y)
            elif kind == 'Line':
                fig = px.line(filtered, x=x, y=y, markers=True)
            elif kind == 'Scatter':
                fig = px.scatter(filtered, x=x, y=y)
            elif kind == 'Pie':
                if filtered[y].dropna().lt(0).any() or filtered[y].sum() <= 0:
                    st.warning('Pie charts require nonnegative values with a positive total.')
                else:
                    fig = px.pie(filtered, names=x, values=y)
        if fig is not None:
            st.plotly_chart(fig, use_container_width=True)
