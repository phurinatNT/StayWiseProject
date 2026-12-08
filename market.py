from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from interface import readable_table, stats


MARKET_FILE = Path(__file__).resolve().parent / 'data' / 'portugal_hotel_nights.csv'
SOURCE_URL = 'https://ec.europa.eu/eurostat/databrowser/view/tour_occ_nim/default/table?lang=en'
FIELDS = {
    'month': 'เดือน',
    'resident_nights': 'ผู้มีถิ่นพำนักในโปรตุเกส (คน-คืน)',
    'nonresident_nights': 'ผู้มีถิ่นพำนักต่างประเทศ (คน-คืน)',
    'total_nights': 'รวม (คน-คืน)',
}


@st.cache_data
def load_market():
    return pd.read_csv(MARKET_FILE, parse_dates=['month'])


@st.dialog('ที่มาและวิธีอ่านข้อมูล')
def market_details():
    st.subheader('คืนเข้าพักในโรงแรมโปรตุเกส')
    st.write('หนึ่งคนพักสามคืน นับเป็นสามคน-คืน สถิตินี้รวมโรงแรมและที่พักประเภทเดียวกันทั่วประเทศ แยกผู้เข้าพักตามประเทศที่พำนัก')
    st.caption('Eurostat · tour_occ_nim · Portugal (PT) · Hotels and similar accommodation (I551) · มกราคม 2015 – ธันวาคม 2017')
    readable_table(pd.DataFrame(FIELDS.items(), columns=['คอลัมน์', 'ความหมาย']))
    st.link_button('ดูชุดข้อมูลต้นทางที่ Eurostat', SOURCE_URL)
    if st.button('ปิดรายละเอียด', width='stretch'):
        st.rerun()


def market_explorer():
    try:
        data = load_market()
    except (OSError, ValueError) as exc:
        st.error(f'เปิดชุดข้อมูลตลาดโรงแรมไม่ได้ ({exc})')
        return
    st.caption('สถิติระดับประเทศ · มกราคม 2015 – ธันวาคม 2017 · Eurostat')
    if st.button('รายละเอียดชุดข้อมูล', icon=':material/info:'):
        market_details()
    years = sorted(data.month.dt.year.unique())
    year = st.selectbox('ปีที่ต้องการสำรวจ', ['ทุกปี', *years])
    selected = data if year == 'ทุกปี' else data[data.month.dt.year.eq(year)]
    peak = selected.loc[selected.total_nights.idxmax()]
    stats([('คืนเข้าพักทั้งหมด', f'{selected.total_nights.sum():,}', 'คน-คืน'),
           ('ผู้พำนักต่างประเทศ', f'{selected.nonresident_nights.sum()/selected.total_nights.sum():.1%}', 'ของคน-คืนทั้งหมด'),
           ('เดือนที่สูงที่สุด', peak.month.strftime('%m/%Y'), f'{peak.total_nights:,} คน-คืน')])
    with st.container(border=True):
        st.subheader('คืนเข้าพักตามถิ่นพำนัก')
        groups = {'resident_nights': 'ในโปรตุเกส', 'nonresident_nights': 'ต่างประเทศ'}
        long = selected.rename(columns=groups).melt('month', value_vars=list(groups.values()), var_name='origin', value_name='nights')
        chart = alt.Chart(long).mark_line(point=True, strokeWidth=3).encode(
            x=alt.X('month:T', title=None, axis=alt.Axis(format='%m/%Y', tickCount=6)),
            y=alt.Y('nights:Q', title='คน-คืน', axis=alt.Axis(format='~s')),
            color=alt.Color('origin:N', title='ถิ่นพำนัก', scale=alt.Scale(domain=list(groups.values()), range=['#b76b36', '#176354'])),
            tooltip=[alt.Tooltip('month:T', title='เดือน', format='%m/%Y'), alt.Tooltip('origin:N', title='ถิ่นพำนัก'), alt.Tooltip('nights:Q', title='คน-คืน', format=',')],
        ).properties(height=270)
        st.altair_chart(chart)
    with st.container(border=True):
        st.subheader('สถิติรายเดือน')
        preview = selected.assign(month=selected.month.dt.strftime('%Y-%m'))
        st.dataframe(preview.rename(columns=FIELDS), hide_index=True, width='stretch')
        st.download_button('ดาวน์โหลดสถิติที่เลือก (.csv)', preview.to_csv(index=False).encode('utf-8-sig'),
                           'staywise-portugal-hotel-nights.csv', 'text/csv', icon=':material/download:')
        st.caption(f'ที่มา [Eurostat · Nights spent at tourist accommodation establishments]({SOURCE_URL})')
