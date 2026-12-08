import altair as alt
import pandas as pd
import streamlit as st

from explorer import load_source
from interface import heading, stats


def navigate(page, source=None):
    st.session_state.page = page
    if source:
        st.session_state.data_source = source


@st.cache_data
def overview_data():
    summaries = []
    trends = []
    for source, hotel in [('city', 'โรงแรมในเมือง'), ('resort', 'รีสอร์ต')]:
        data, _ = load_source(source)
        summaries.append((hotel, len(data), int(data.cancelled.sum()), data.lead_days.sum()))
        months = data.groupby(pd.Grouper(key='arrival_date', freq='MS')).size()
        trends.append(months.rename('bookings').reset_index().assign(hotel=hotel))
    return summaries, pd.concat(trends, ignore_index=True)


def overview():
    with st.container(key='overview_hero'):
        heading('HOTEL ANALYTICS', 'ภาพรวมการจองโรงแรม', 'ติดตามยอดจองของโรงแรมในเมืองและรีสอร์ตในโปรตุเกส แล้วเจาะดูปัจจัยที่เกี่ยวข้องกับการยกเลิก')
        st.button('ประเมินการจอง', icon=':material/arrow_forward:', on_click=navigate, args=('ประเมินการจอง',), type='primary')
    try:
        summaries, monthly = overview_data()
    except (OSError, ValueError) as exc:
        st.error(f'โหลดข้อมูลภาพรวมไม่ได้ ({exc})')
        return
    total = sum(row[1] for row in summaries)
    cancelled = sum(row[2] for row in summaries)
    st.subheader('สรุปข้อมูลการจอง')
    stats([('ยอดจองทั้งหมด', f'{total:,}', 'รวมโรงแรมทั้งสองแห่ง'),
           ('อัตราการยกเลิก', f'{cancelled/total:.1%}', f'ยกเลิก {cancelled:,} รายการ'),
           ('จองล่วงหน้าเฉลี่ย', f'{sum(row[3] for row in summaries)/total:,.1f}', 'วันก่อนเข้าพัก')])
    main, side = st.columns([1.6, 1], gap='medium')
    with main, st.container(border=True, key='trend_card'):
        st.subheader('แนวโน้มการจอง')
        st.caption('จำนวนรายการตามเดือนที่กำหนดเข้าพัก · ก.ค. 2015 – ส.ค. 2017')
        chart = alt.Chart(monthly).mark_line(strokeWidth=3, point=alt.OverlayMarkDef(size=25)).encode(
            x=alt.X('arrival_date:T', title=None, axis=alt.Axis(format='%m/%y', tickCount=5, grid=False)),
            y=alt.Y('bookings:Q', title='รายการ', axis=alt.Axis(format='~s', tickCount=4)),
            color=alt.Color('hotel:N', title=None, scale=alt.Scale(domain=[row[0] for row in summaries], range=['#126452', '#b6783e']),
                            legend=alt.Legend(orient='bottom')),
            tooltip=[alt.Tooltip('hotel:N', title='ประเภท'), alt.Tooltip('arrival_date:T', title='เดือน', format='%m/%Y'),
                     alt.Tooltip('bookings:Q', title='การจอง', format=',')],
        ).properties(height=215).configure_view(stroke=None)
        st.altair_chart(chart)
    with side, st.container(border=True, key='hotel_card'):
        st.subheader('การจองแยกตามโรงแรม')
        for (hotel, bookings, lost, _), source, location in zip(summaries, ['city', 'resort'], ['ลิสบอน', 'อัลการ์ฟ']):
            st.markdown(f'<div class="hotel-summary"><span>{location}</span><strong>{hotel}</strong><b>{bookings:,}</b></div>', unsafe_allow_html=True)
            st.progress(bookings / total)
            st.caption(f'{bookings/total:.1%} ของยอดจองทั้งหมด · ยกเลิก {lost/bookings:.1%}')
            st.button(f'สำรวจข้อมูล{hotel}', key=f'open_{source}', on_click=navigate,
                      args=('สำรวจข้อมูล', source), icon=':material/arrow_outward:')
