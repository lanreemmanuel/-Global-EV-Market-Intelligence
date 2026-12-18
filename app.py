from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title='Global EV Market Intelligence', layout='wide')
ROOT = Path(__file__).parent
TEAL, BLUE, GOLD = '#00897B', '#1565C0', '#F9A825'
@st.cache_data
def load_data():
    d = pd.read_csv(ROOT / 'data/EV_Annual_Country_Data.csv')
    return d[d.complete_year].copy(), pd.read_csv(ROOT / 'data/world_annual.csv')

def total(d, col):
    return d[col].sum(min_count=1)
def pct(a,b):
    return 100*a/b if pd.notna(b) and b > 0 else float('nan')
def fmt(x, suffix=''):
    return f'{x:,.2f}{suffix}' if pd.notna(x) else 'N/A'
def chart(fig):
    fig.update_layout(margin=dict(l=10,r=10,t=45,b=10), template='plotly_white')
    st.plotly_chart(fig, use_container_width=True)

d, world = load_data()
st.title('Global EV Market Intelligence')
st.caption('DAS7000 | Ember monthly EV sales | Complete reporting years only')
year = st.sidebar.selectbox('Year', sorted(d.year.unique(), reverse=True))
region = st.sidebar.selectbox('Continent', ['All']+sorted(d.continent.dropna().unique()))
h = d[d.year <= year].copy()
if region != 'All': h = h[h.continent == region]
country = st.sidebar.selectbox('Country', ['All']+sorted(h.loc[h.year==year,'area'].unique()))
if country != 'All': h = h[h.area==country]
tech = st.sidebar.selectbox('Vehicle technology', ['EV','BEV','PHEV'])
col = {'EV':'ev_registrations','BEV':'bev_registrations','PHEV':'phev_registrations'}[tech]
n = st.sidebar.slider('Top markets', 5,20,10)
a = h[h.year==year].copy()
if a.empty: st.warning('No matching markets.'); st.stop()
valid = a.dropna(subset=[col,'total_registrations'])
paired = a.dropna(subset=['ev_registrations','previous_ev_registrations'])
growth = pct(total(paired,'ev_registrations')-total(paired,'previous_ev_registrations'),total(paired,'previous_ev_registrations'))
share = pct(total(valid,col),total(valid,'total_registrations'))
bev = pct(total(a,'bev_registrations'),total(a,'ev_registrations'))
st.caption(f'{year} | {region} | {country} | Country totals represent covered markets, not the published World aggregate.')
k=st.columns(5)
k[0].metric(f'{tech} registrations', f'{total(a,col):,.0f}' if pd.notna(total(a,col)) else 'N/A')
k[1].metric(f'{tech} market share',fmt(share,'%'))
k[2].metric('EV annual growth',fmt(growth,'%'))
k[3].metric('BEV proportion of EV',fmt(bev,'%'))
k[4].metric('Markets covered',a.area.nunique())
if a[col].isna().any(): st.caption(f'{a[col].isna().sum()} markets have missing {tech} counts; missing values are not treated as zero.')
t1,t2,t3,t4=st.tabs(['Executive overview','Strategic intelligence','Sensitivity analysis','Business insights'])
with t1:
    l,r=st.columns(2)
    with l:
        trend=h.groupby('year')[col].sum(min_count=1).reset_index()
        chart(px.line(trend,x='year',y=col,markers=True,title=f'{tech} registration trends',color_discrete_sequence=[TEAL]))
        m=a.copy(); m['selected_share']=100*m[col]/m.total_registrations.where(m.total_registrations>0)
        chart(px.choropleth(m,locations='iso_3_code',color='selected_share',hover_name='area',color_continuous_scale='Teal',title=f'{tech} adoption (%)'))
    with r:
        top=a.nlargest(n,col).sort_values(col)
        chart(px.bar(top,x=col,y='area',orientation='h',title=f'Top {n} {tech} markets',color_discrete_sequence=[TEAL]))
        mix=pd.DataFrame({'Technology':['BEV','PHEV'],'Registrations':[total(a,'bev_registrations'),total(a,'phev_registrations')]}).dropna()
        if not mix.empty and mix.Registrations.sum()>0:
            fig=px.pie(mix,names='Technology',values='Registrations',hole=.45,title='Reported BEV vs PHEV registrations',color_discrete_sequence=[BLUE,GOLD]); fig.update_traces(textinfo='label+percent'); chart(fig)
        st.caption('Technology mix uses reported counts; missing drivetrain observations are excluded.')
    st.subheader('Published World aggregate (independent of country filters)')
    w=world[world.year<=year].copy(); w['EV share (%)']=100*w['Electric vehicle (BEV+PHEV)']/w['All drivetrains']
    chart(px.line(w,x='year',y='Electric vehicle (BEV+PHEV)',markers=True,title='World EV registrations',color_discrete_sequence=[TEAL]))
    if not w.empty: st.write(f"Latest available World year: {int(w.iloc[-1].year)} | EV registrations: {w.iloc[-1]['Electric vehicle (BEV+PHEV)']:,.0f} | EV share: {w.iloc[-1]['EV share (%)']:.2f}%")
with t2:
    st.caption('Strategic charts use all EV technologies, irrespective of the technology selector.')
    threshold=st.number_input('Minimum previous-year EV registrations',min_value=1,value=1000,step=500)
    s=a[(a.ev_registrations>0)&(a.total_registrations>0)].dropna(subset=['ev_market_share_pct']).copy()
    if not s.empty:
        fig=px.scatter(s,x='ev_registrations',y='ev_market_share_pct',size='total_registrations',color='continent',hover_name='area',log_x=True,title='Strategic market opportunities'); fig.add_vline(x=s.ev_registrations.median(),line_dash='dash'); fig.add_hline(y=s.ev_market_share_pct.median(),line_dash='dash'); chart(fig)
    emerging=a[a.previous_ev_registrations>=threshold].dropna(subset=['growth_pct']).nlargest(n,'growth_pct').sort_values('growth_pct')
    chart(px.bar(emerging,x='growth_pct',y='area',orientation='h',title='Emerging market growth (%)',color_discrete_sequence=[BLUE]))
    tree=a[a.ev_registrations>0].copy()
    if not tree.empty:
        tree['Contribution (%)']=100*tree.ev_registrations/tree.ev_registrations.sum(); fig=px.treemap(tree,path=['area'],values='ev_registrations',color='Contribution (%)',color_continuous_scale='Teal',title='Market concentration risk'); fig.update_traces(textinfo='label+percent root'); chart(fig)
with t3:
    st.caption('Scenarios use the selected country scope and all EV technologies. These are descriptive robustness checks, not forecasts.')
    base=a.dropna(subset=['ev_registrations','total_registrations']); base=base[base.total_registrations>0]
    largest=base.nlargest(1,'ev_registrations').area.tolist(); excluded=base[~base.area.isin(largest)]
    rows=[]
    for label,b in [('Baseline',base),('Exclude largest market',excluded)]:
        rows.append({'Scenario':label,'Markets':len(b),'EV registrations':total(b,'ev_registrations'),'Weighted share (%)':pct(total(b,'ev_registrations'),total(b,'total_registrations')),'Unweighted share (%)':(100*b.ev_registrations/b.total_registrations).mean()})
    st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
    st.write('Excluded market: '+(', '.join(largest) or 'None'))
    limits=st.multiselect('Compare minimum prior-year volumes',[100,500,1000,5000,10000],default=[500,1000,5000])
    records=[]
    for limit in limits:
        b=a[a.previous_ev_registrations>=limit].dropna(subset=['growth_pct']).nlargest(n,'growth_pct')
        records.append({'Threshold':limit,'Eligible markets':int((a.previous_ev_registrations.ge(limit)&a.growth_pct.notna()).sum()),'Leading markets':', '.join(b.area)})
    st.dataframe(pd.DataFrame(records),hide_index=True,use_container_width=True)
    st.caption('Incomplete-year sensitivity cannot be evaluated from this complete-year export.')
with t4:
    st.subheader('Executive interpretation')
    lead=a.dropna(subset=['ev_registrations']).nlargest(1,'ev_registrations')
    if not lead.empty:
        name=lead.iloc[0].area; concentration=pct(lead.iloc[0].ev_registrations,total(a,'ev_registrations'))
        st.write(f'{name} accounts for {concentration:.2f}% of EV registrations in the selected scope. Assess geographic dependency before allocating investment.')
    st.write('Compare market scale, penetration and growth together. Validate charging infrastructure, regulation, affordability and competitive conditions before market entry.')
    st.write('Historical country coverage varies. Growth uses matched current and previous observations; missing drivetrain counts remain missing. Associations do not establish causation.')
    st.dataframe(a,hide_index=True,use_container_width=True)
    st.download_button('Download filtered data',a.to_csv(index=False),'ev_filtered.csv','text/csv')
st.sidebar.markdown('[Dataset source: Ember](https://ember-energy.org/data/monthly-ev-sales-data/)')
