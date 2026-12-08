from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from interface import readable_table, stats
from market import market_explorer


ROOT = Path(__file__).resolve().parent
SOURCES = {
    'project': 'ชุดข้อมูลโครงการ · สำหรับฝึกโมเดล',
    'city': 'โรงแรมในเมือง · ลิสบอน',
    'resort': 'รีสอร์ต · อัลการ์ฟ',
    'market': 'ตลาดโรงแรมโปรตุเกส · คืนเข้าพักรายเดือน',
}
LABELS = {
    'booking_id': 'รหัสการจอง', 'lead_days': 'จองล่วงหน้า (วัน)', 'nights': 'จำนวนคืน',
    'guests': 'จำนวนผู้เข้าพัก', 'special_requests': 'จำนวนคำขอพิเศษ',
    'deposit_paid': 'สถานะการจ่ายมัดจำ (yes / no)', 'room_type': 'ประเภทห้องที่จอง',
    'cancelled': 'ผลการจอง (0 = ไม่ยกเลิก, 1 = ยกเลิก)', 'arrival_date': 'วันที่กำหนดเข้าพัก',
    'reserved_room_type': 'รหัสประเภทห้องที่จองตามต้นทาง', 'deposit_type': 'เงื่อนไขมัดจำ',
    'market_segment': 'กลุ่มตลาดที่มาของการจอง', 'adr': 'ราคาห้องเฉลี่ยต่อวัน (ยูโร)',
}
DEPOSITS = {
    'yes': 'จ่ายมัดจำแล้ว', 'no': 'ยังไม่จ่ายมัดจำ', 'No Deposit': 'ไม่เรียกมัดจำ',
    'Non Refund': 'มัดจำแบบไม่คืนเงิน', 'Refundable': 'มัดจำแบบคืนเงินได้',
}
OUTCOMES = {0: 'ไม่ยกเลิก', 1: 'ยกเลิก'}


@st.cache_data
def load_source(source):
    if source == 'project':
        raw = pd.read_excel(ROOT / 'hotel_dataset.xlsx', sheet_name='Raw_Data')
        data = raw.drop_duplicates().copy()
        for col in ['room_type', 'deposit_paid']:
            data[col] = data[col].str.strip().str.lower()
        for col in ['guests', 'nights', 'special_requests']:
            data[col] = data[col].where(data[col].mod(1).eq(0))
        return data, len(raw)
    data = pd.read_csv(ROOT / 'data' / f'{source}.csv.gz', parse_dates=['arrival_date'])
    return data, len(data)


def breakdown(data, column, title):
    labels = DEPOSITS if column in ('deposit_type', 'deposit_paid') else {}
    groups = (data.groupby(column, dropna=False).cancelled.agg(['size', 'mean'])
              .reset_index().rename(columns={column: 'group', 'size': 'bookings', 'mean': 'rate'}))
    groups['group'] = groups.group.fillna('ไม่ระบุ').replace(labels)
    st.subheader(title)
    chart = alt.Chart(groups).mark_bar(color='#247364', cornerRadiusEnd=4).encode(
        x=alt.X('rate:Q', title='อัตรายกเลิก', scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format='%')),
        y=alt.Y('group:N', title=None, sort='-x', axis=alt.Axis(labelLimit=175)),
        tooltip=[alt.Tooltip('group:N', title='กลุ่ม'), alt.Tooltip('bookings:Q', title='การจอง', format=','),
                 alt.Tooltip('rate:Q', title='อัตรายกเลิก', format='.2%')],
    ).properties(height=max(110, 32 * len(groups)))
    st.altair_chart(chart)


@st.dialog('เกี่ยวกับชุดข้อมูล')
def source_details(source, data, raw_count):
    st.subheader(SOURCES[source])
    st.write(f'{len(data):,} รายการ · {len(data.columns)} คอลัมน์')
    if source == 'project':
        st.write(f'ใช้ฝึกและทดสอบโมเดลประเมินการยกเลิก ข้อมูลต้นทาง {raw_count:,} แถว ก่อนตัดรายการซ้ำ')
    else:
        st.write('ข้อมูลการจองรายรายการในโปรตุเกส ตั้งแต่กรกฎาคม 2015 ถึงสิงหาคม 2017')
        st.caption('[Antonio, de Almeida และ Nunes](https://doi.org/10.1016/j.dib.2018.11.126) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)')
    readable_table(pd.DataFrame({'คอลัมน์': data.columns, 'ความหมาย': [LABELS[c] for c in data]}))
    if st.button('ปิดรายละเอียด', width='stretch'):
        st.rerun()


def explore():
    source = st.selectbox('ชุดข้อมูลที่ต้องการสำรวจ', list(SOURCES), format_func=SOURCES.get, key='data_source')
    if source == 'market':
        market_explorer()
        return
    try:
        data, raw_count = load_source(source)
    except (OSError, ValueError) as exc:
        st.error(f'เปิดชุดข้อมูลไม่ได้ กรุณาตรวจไฟล์ของชุดที่เลือก ({exc})')
        return
    project = source == 'project'
    if st.button('รายละเอียดชุดข้อมูล', icon=':material/info:'):
        source_details(source, data, raw_count)
    if project:
        st.caption(f'ข้อมูลที่ใช้พัฒนา Decision Tree · ตัดแถวซ้ำทั้งแถว {raw_count - len(data):,} รายการ')
    else:
        st.caption('ข้อมูลการจองจริงในโปรตุเกส ก.ค. 2015 – ส.ค. 2017 สำหรับสำรวจเพิ่มเติม '
                   '· [Antonio, de Almeida และ Nunes](https://doi.org/10.1016/j.dib.2018.11.126) · '
                   '[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)')
    room = 'room_type' if project else 'reserved_room_type'
    deposit = 'deposit_paid' if project else 'deposit_type'
    with st.container(border=True):
        cols = st.columns(2 if project else 3)
        selected_room = cols[0].selectbox('ประเภทห้อง', ['ทุกประเภท', *sorted(data[room].dropna().unique())], key=f'{source}_room')
        outcome = cols[1].selectbox('ผลการจอง', ['ทุกสถานะ', *OUTCOMES.values()], key=f'{source}_outcome')
        filtered = data
        if not project:
            first, last = data.arrival_date.min().date(), data.arrival_date.max().date()
            dates = cols[2].date_input('ช่วงวันเข้าพัก', (first, last), min_value=first,
                                       max_value=last, format='DD/MM/YYYY', key=f'{source}_dates')
            if len(dates) != 2:
                st.info('เลือกวันเริ่มต้นและวันสิ้นสุดเพื่อแสดงข้อมูล')
                return
            filtered = filtered[filtered.arrival_date.between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]
            segments = st.multiselect('กลุ่มตลาด', sorted(data.market_segment.dropna().unique()),
                                      placeholder='ทุกกลุ่มตลาด', key=f'{source}_segments')
            if segments:
                filtered = filtered[filtered.market_segment.isin(segments)]
        if selected_room != 'ทุกประเภท':
            filtered = filtered[filtered[room].eq(selected_room)]
        if outcome != 'ทุกสถานะ':
            filtered = filtered[filtered.cancelled.map(OUTCOMES).eq(outcome)]

    if filtered.empty:
        st.info('ไม่พบการจองที่ตรงกับตัวกรอง ลองเลือกห้องประเภทอื่นหรือขยายช่วงข้อมูล')
        return
    total = len(filtered)
    cancelled = int(filtered.cancelled.sum())
    lead = filtered.lead_days.mean()
    stats([('การจองที่เลือก', f'{total:,}', f'จาก {len(data):,} รายการ'),
           ('ยกเลิก', f'{cancelled:,}', f'{cancelled / total:.1%} ของที่เลือก'),
           ('ไม่ยกเลิก', f'{total - cancelled:,}', f'{1 - cancelled / total:.1%} ของที่เลือก'),
           ('จองล่วงหน้าเฉลี่ย', f'{lead:.1f}' if pd.notna(lead) else '—', 'วันก่อนเข้าพัก')])
    if not project:
        with st.container(border=True):
            st.subheader('การจองตามเดือนที่กำหนดเข้าพัก')
            monthly = (filtered.groupby([pd.Grouper(key='arrival_date', freq='MS'), 'cancelled'])
                       .size().unstack(fill_value=0).reindex(columns=[0, 1], fill_value=0))
            months = pd.date_range(pd.Timestamp(dates[0]).replace(day=1), pd.Timestamp(dates[1]), freq='MS')
            series = (monthly.reindex(months, fill_value=0).rename(columns=OUTCOMES)
                      .rename_axis('month').reset_index().melt('month', var_name='status', value_name='count'))
            chart = alt.Chart(series).mark_bar().encode(
                x=alt.X('yearmonth(month):T', title=None, axis=alt.Axis(format='%m/%Y')),
                y=alt.Y('count:Q', title='จำนวนการจอง'),
                color=alt.Color('status:N', title=None, scale=alt.Scale(domain=list(OUTCOMES.values()), range=['#247364', '#bd6b4c'])),
                tooltip=[alt.Tooltip('month:T', title='เดือน', format='%m/%Y'), alt.Tooltip('status:N', title='ผลการจอง'),
                         alt.Tooltip('count:Q', title='จำนวน', format=',')],
            ).properties(height=240)
            st.altair_chart(chart)
        with st.expander('เปรียบเทียบกลุ่มตลาดและราคาห้องพัก'):
            segments_table = filtered.groupby('market_segment', dropna=False).agg(
                bookings=('cancelled', 'size'), rate=('cancelled', 'mean'), adr=('adr', 'mean')
            ).sort_values('bookings', ascending=False)
            segments_table['rate'] = segments_table.rate.map('{:.1%}'.format)
            segments_table['adr'] = segments_table.adr.map(lambda price: f'{price:,.2f}' if pd.notna(price) else '—')
            readable_table(segments_table.rename_axis('กลุ่มตลาด').reset_index().rename(columns={
                'bookings': 'จำนวนจอง', 'rate': 'อัตรายกเลิก', 'adr': 'ADR เฉลี่ยต่อการจอง (€)',
            }))
    a, b = st.columns(2)
    with a, st.container(border=True):
        breakdown(filtered, deposit, 'อัตรายกเลิกตามมัดจำ')
    with b, st.container(border=True):
        st.subheader('ระยะจองล่วงหน้าแยกตามผลการจอง')
        summary = filtered.groupby('cancelled').lead_days.agg(['count', 'mean']).rename(index=OUTCOMES)
        summary['mean'] = summary['mean'].map(lambda v: f'{v:.1f}' if pd.notna(v) else '—')
        readable_table(summary.rename_axis('ผลการจอง').reset_index().rename(
            columns={'count': 'รายการที่ทราบวัน', 'mean': 'เฉลี่ย (วัน)'}))
    with st.container(border=True):
        st.subheader('รายการจอง')
        st.caption(f'แสดง {min(100, total):,} รายการแรก · ไฟล์ CSV รวมทั้ง {total:,} รายการตามตัวกรอง')
        preview = filtered.head(100).copy()
        preview['cancelled'] = preview.cancelled.map(OUTCOMES)
        if not project:
            preview['arrival_date'] = preview.arrival_date.dt.strftime('%Y-%m-%d')
        st.dataframe(preview.rename(columns={**LABELS, 'cancelled': 'ผลการจอง'}), hide_index=True, width='stretch')
        st.download_button('ดาวน์โหลดรายการที่เลือก (.csv)', filtered.to_csv(index=False).encode('utf-8-sig'),
                           f'staywise-{source}.csv', 'text/csv', icon=':material/download:')
    with st.expander('พจนานุกรมข้อมูลและการตรวจคุณภาพ'):
        readable_table(pd.DataFrame({'คอลัมน์': data.columns, 'ความหมาย': [LABELS[c] for c in data],
                                     'ค่าว่างทั้งชุด': data.isna().sum().to_numpy()}))
        if project:
            st.write('ปรับตัวพิมพ์และช่องว่างในหมวดหมู่ และแทนค่าทศนิยมของจำนวนคน คืน และคำขอด้วยค่าว่าง '
                     'กราฟใช้ค่าที่ทราบ ส่วนขั้นตอนฝึกโมเดลเรียนรู้ค่าเติมจากชุดฝึก')
        else:
            st.write('จำนวนคืนรวมคืนวันธรรมดาและสุดสัปดาห์ จำนวนคนรวมผู้ใหญ่ เด็ก และทารก '
                     'เก็บแต่ละการจองตามต้นทาง รวมถึงรายการที่มีรายละเอียดเหมือนกัน')
            st.caption('[ข้อมูลต้นทางฉบับ TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11)')
