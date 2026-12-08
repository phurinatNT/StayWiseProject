from pathlib import Path
import json
import pandas as pd
import streamlit as st
from explorer import explore
from interface import heading, readable_table, stats
from model_utils import load_model, predict
from overview import overview

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='StayWise | Hotel Analytics', page_icon='🏨', layout='wide', initial_sidebar_state='auto')
st.markdown('<style>' + (ROOT / 'style.css').read_text(encoding='utf-8') + '</style>', unsafe_allow_html=True)

@st.cache_data
def model_source():
    return load_model()

@st.cache_data
def training_results():
    """โหลดค่า CV F1 จากผลการทดลอง Decision Tree และ KNN"""
    path = ROOT / 'gridsearch_results.json'
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None

try:
    model = model_source()
except (OSError, ValueError) as error:
    st.error('โหลด model.json ไม่สำเร็จ กรุณาตรวจว่าอัปโหลดไฟล์โมเดลพร้อม app.py แล้ว')
    st.stop()

DEFAULTS = {'lead_days': 60.0, 'nights': 3, 'guests': 2, 'special_requests': 1, 'deposit': 'จ่ายมัดจำแล้ว', 'room': 'Standard — ห้องมาตรฐาน'}
def set_defaults(sample=False):
    values = DEFAULTS.copy()
    if sample:
        values.update(lead_days=90.0, nights=5, guests=2, special_requests=0, deposit='ยังไม่จ่ายมัดจำ')
    for key, value in values.items():
        st.session_state[key] = value
    st.session_state.pop('assessment', None)
    st.session_state.pop('assessed_inputs', None)
    st.toast('กรอกตัวอย่างการจองแล้ว' if sample else 'คืนค่าเริ่มต้นแล้ว', icon='✅')


@st.dialog('ผลประเมินการจอง')
def assessment_dialog(result):
    high = bool(result['cancelled'])
    label = 'มีแนวโน้มยกเลิก' if high else 'มีแนวโน้มไม่ยกเลิก'
    st.markdown(
        f'<div class="score-summary {"high" if high else "low"}"><span>{label}</span>'
        f'<strong>{result["score"] * 100:.1f}<small> / 100</small></strong>'
        '<p>คะแนนความเสี่ยงจาก Decision Tree</p></div>', unsafe_allow_html=True)
    st.write('ติดตามยืนยันวันเข้าพักและเงื่อนไขมัดจำกับลูกค้า' if high else 'ยืนยันวันเข้าพักตามขั้นตอนปกติของโรงแรม')
    st.caption('คะแนนนี้มาจากโมเดลที่ถ่วงน้ำหนักคลาส การตีความเป็นโอกาสยกเลิกจริงต้องอาศัยการปรับเทียบเพิ่มเติม')
    if result['outside_training_range']:
        st.warning('บางค่าอยู่นอกช่วงข้อมูลที่ใช้ฝึกโมเดล')
    if st.button('ปิดผลประเมิน', type='primary', width='stretch'):
        st.rerun()

for key, value in DEFAULTS.items():
    # Reassign on every page to preserve widget values when navigation hides them.
    st.session_state[key] = st.session_state.get(key, value)

with st.sidebar:
    st.markdown('<div class="brand"><span class="brandmark">S</span><div>StayWise<small>Hotel Analytics</small></div></div>', unsafe_allow_html=True)
    navigation = {'ภาพรวม': 'space_dashboard', 'ประเมินการจอง': 'fact_check',
                  'สำรวจข้อมูล': 'database', 'ผลทดสอบโมเดล': 'monitoring'}
    page = st.radio('พื้นที่ทำงาน', list(navigation), key='page',
                    format_func=lambda name: f':material/{navigation[name]}:　{name}')
    st.markdown('<div class="side-note">ผู้จัดทำ<br><strong>ภูริณัฐ สมศรี</strong></div>', unsafe_allow_html=True)

if page == 'ภาพรวม':
    overview()
elif page == 'ประเมินการจอง':
    heading('BOOKING ASSESSMENT', 'ประเมินการจอง', 'ดูแนวโน้มการยกเลิกและปัจจัยที่มีผลต่อการจองแต่ละรายการ')
    left, right = st.columns([1.1, 1], gap='large')
    with left:
        with st.container(border=True, key='booking_card'):
            st.markdown('<div class="paneltitle">ข้อมูลการจอง</div>', unsafe_allow_html=True)
            st.caption('กรอกรายละเอียดตามที่ทราบในวันที่จอง')
            st.button('ใช้ข้อมูลตัวอย่าง', on_click=set_defaults, args=(True,), key='sample')
            with st.form('booking_form'):
                lead_col, nights_col = st.columns(2)
                lead = lead_col.number_input('จองล่วงหน้า (วัน)', min_value=0.0, max_value=3650.0,
                                             step=1.0, key='lead_days', help='นับจากวันที่จองถึงวันเข้าพัก')
                nights = nights_col.number_input('จำนวนคืนที่เข้าพัก', min_value=1, max_value=365,
                                                 step=1, key='nights', help='เช่น เข้าพักวันที่ 10 และออกวันที่ 12 เท่ากับ 2 คืน')
                guests_col, requests_col = st.columns(2)
                guests = guests_col.number_input('จำนวนผู้เข้าพัก (คน)', min_value=1, max_value=100, step=1, key='guests')
                requests = requests_col.number_input('จำนวนคำขอพิเศษ', min_value=0, max_value=100, step=1,
                                                     key='special_requests', help='เช่น ขอเตียงเสริมหรือห้องชั้นสูง ถ้าไม่มีให้กรอก 0')
                deposit = st.selectbox('สถานะมัดจำ', ['จ่ายมัดจำแล้ว', 'ยังไม่จ่ายมัดจำ'], key='deposit')
                room = st.selectbox('ประเภทห้องพักที่จอง', ['Standard — ห้องมาตรฐาน', 'Deluxe — ห้องดีลักซ์', 'Family — ห้องครอบครัว'], key='room')
                submitted = st.form_submit_button('ประเมินความเสี่ยงการยกเลิก', type='primary', width='stretch')
            if submitted:
                inputs = {'lead_days': lead, 'nights': nights, 'guests': guests, 'special_requests': requests, 'deposit_paid': 'yes' if deposit == 'จ่ายมัดจำแล้ว' else 'no', 'room_type': room.split(' — ')[0].lower()}
                try:
                    st.session_state['assessment'] = predict(model, inputs)
                    st.session_state['assessed_inputs'] = inputs
                except ValueError as error:
                    st.error(str(error))
                else:
                    assessment_dialog(st.session_state['assessment'])
            st.button('เริ่มใหม่', on_click=set_defaults, key='reset', width='stretch')
            st.caption('ไม่ต้องกรอกชื่อหรือข้อมูลติดต่อของลูกค้า')
    with right:
        with st.container(border=True, key='result_card'):
            st.markdown('<div class="paneltitle">ผลการประเมิน</div>', unsafe_allow_html=True)
            result = st.session_state.get('assessment')
            if not result:
                st.markdown('<div class="sw-empty"><span class="sw-empty-icon" aria-hidden="true">⌁</span><p class="sw-empty-title">รอข้อมูลการจอง</p><p class="sw-empty-description">กรอกข้อมูลการจอง แล้วกดปุ่ม<br>“ประเมินความเสี่ยงการยกเลิก”</p><p class="sw-empty-meta">Decision Tree · ทดสอบกับข้อมูล 210 รายการ</p></div>', unsafe_allow_html=True)
            else:
                high = bool(result['cancelled'])
                color = '#b42338' if high else '#08734f'
                label = 'มีแนวโน้มยกเลิก' if high else 'มีแนวโน้มไม่ยกเลิก'
                st.markdown(f'<div class="resultlabel">ผลที่โมเดลทำนาย</div><h2 style="color:{color}">{label}</h2>', unsafe_allow_html=True)
                st.metric('คะแนนความเสี่ยงของโมเดล', f'{result["score"] * 100:.1f} / 100')
                st.progress(result['score'])
                st.caption('คะแนนจากโมเดลที่ถ่วงน้ำหนักคลาส ไม่ใช่เปอร์เซ็นต์โอกาสยกเลิกจริง โมเดลจัดอยู่ในกลุ่มเสี่ยงเมื่อคะแนนมากกว่า 50 จาก 100')
                message = 'ควรติดตามยืนยันวันเข้าพักและเงื่อนไขมัดจำกับลูกค้า ไม่ควรยกเลิกการจองแทนลูกค้าจากผลโมเดลเพียงอย่างเดียว' if high else 'ดูแลการจองตามขั้นตอนปกติ และยืนยันก่อนเข้าพักตามนโยบายโรงแรม ผลนี้ไม่ได้รับประกันว่าจะไม่มีการยกเลิก'
                st.info(message)
                st.markdown('**เหตุผลตามเส้นทาง Decision Tree**')
                names = {'num__lead_days': 'วันจองล่วงหน้า', 'num__nights': 'จำนวนคืน', 'num__guests': 'จำนวนผู้เข้าพัก', 'num__special_requests': 'จำนวนคำขอพิเศษ'}
                inputs = st.session_state['assessed_inputs']
                for step in result['path']:
                    if step['feature'] == 'cat__deposit_paid_no':
                        text = 'สถานะมัดจำ: ' + ('จ่ายแล้ว' if inputs['deposit_paid'] == 'yes' else 'ยังไม่จ่าย')
                    else:
                        condition = 'ไม่เกิน' if step['left'] else 'มากกว่า'
                        text = f'{names.get(step["feature"], step["feature"])}: {step["value"]:g} ({condition} {step["threshold"]:g})'
                    st.markdown(f'- {text}')
                if result['outside_training_range']:
                    st.warning('บางค่าอยู่นอกช่วงที่พบใน Dataset ผลทำนายอาจไม่น่าเชื่อถือเท่าข้อมูลที่โมเดลเคยเรียนรู้')
                with st.expander('ข้อมูลที่ใช้ประเมินครั้งล่าสุด'):
                    display = pd.DataFrame([inputs]).rename(columns={'lead_days': 'วันจองล่วงหน้า', 'nights': 'จำนวนคืน', 'guests': 'ผู้เข้าพัก', 'special_requests': 'คำขอพิเศษ', 'deposit_paid': 'มัดจำ', 'room_type': 'ประเภทห้อง'})
                    display['มัดจำ'] = display['มัดจำ'].map({'yes': 'จ่ายแล้ว', 'no': 'ยังไม่จ่าย'})
                    display['ประเภทห้อง'] = display['ประเภทห้อง'].map({'standard': 'มาตรฐาน', 'deluxe': 'ดีลักซ์', 'family': 'ครอบครัว'})
                    readable_table(display)
                st.caption('หากเปลี่ยนข้อมูล กรุณากดประเมินอีกครั้งเพื่ออัปเดตผล')
            st.markdown('<div class="modelnote"><strong>ใช้เป็นข้อมูลประกอบการวางแผน</strong><p>Recall 62% และ Precision 34.07% สำหรับกลุ่มยกเลิก โมเดลยังมีข้อผิดพลาด ควรยืนยันกับลูกค้าก่อนดำเนินการ</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="insight"><strong>สถานะมัดจำในชุดข้อมูลฝึกและทดสอบ</strong><p>กลุ่มไม่จ่ายมัดจำยกเลิก 38.24% เทียบกับ 9.25% ของกลุ่มที่จ่ายแล้ว ความสัมพันธ์นี้ไม่ได้ยืนยันเหตุและผล</p></div>', unsafe_allow_html=True)

elif page == 'สำรวจข้อมูล':
    heading('DATA EXPLORER', 'สำรวจข้อมูลการจอง', 'เลือกชุดข้อมูลและเปรียบเทียบพฤติกรรมการจองตามกลุ่มที่สนใจ')
    explore()

else:
    heading('MODEL EVALUATION', 'ผลทดสอบโมเดล', 'เปรียบเทียบ Decision Tree และ KNN บนชุดข้อมูลโครงการที่กันไว้สำหรับทดสอบ')
    training = training_results()
    cv_scores = {}
    if training:
        cv_scores = {
            name: details['cv_mean_f1']
            for name, details in training.get('models', {}).items()
            if 'cv_mean_f1' in details
        }
    cv_average = sum(cv_scores.values()) / len(cv_scores) if cv_scores else None
    selected_cv = cv_scores.get(training.get('selected_by_cv')) if training else None
    stats([
        ('Train', '840', '80% ของข้อมูล'),
        ('Test', '210', '20% · ยกเลิกจริง 50 รายการ'),
        ('ค่าเฉลี่ย CV F1 รวม', f'{cv_average * 100:.2f}%' if cv_average is not None else '—', 'เฉลี่ยจาก Decision Tree และ KNN'),
        ('โมเดลที่เลือก', training.get('selected_by_cv', 'Decision Tree') if training else 'Decision Tree', f'CV F1 {selected_cv * 100:.2f}%' if selected_cv is not None else 'เลือกตาม F1'),
    ])
    st.write('')
    with st.container(border=True):
        st.subheader('เปรียบเทียบผลบนชุด Test')
        scores = pd.DataFrame([
            ['Decision Tree — ใช้ในแอป', '53.41%', '62.38%', '34.07%', '62.00%', '43.97%'],
            ['KNN', '35.11%', '73.81%', '40.74%', '22.00%', '28.57%'],
            ['ทายว่าไม่ยกเลิกทุกคน', '—', '76.19%', '—', '0.00%', '0.00%'],
        ], columns=['โมเดล', 'CV F1 เฉลี่ย', 'Accuracy', 'Precision', 'Recall', 'F1'])
        readable_table(scores)
        st.caption('CV F1 คือค่าเฉลี่ยจาก Stratified 5-Fold บน Train ส่วน Precision, Recall และ F1 เป็นค่าของกลุ่ม cancelled = 1 บน Test')
    a, b = st.columns(2, gap='large')
    with a, st.container(border=True):
        st.subheader('Confusion Matrix: Decision Tree')
        cm = pd.DataFrame(model['metrics']['confusion'], index=['ไม่ยกเลิกจริง', 'ยกเลิกจริง'], columns=['ทายว่าไม่ยกเลิก', 'ทายว่ายกเลิก'])
        readable_table(cm, show_index=True)
        st.info('ตรวจพบผู้ยกเลิกจริง 31 จาก 50 รายการ พลาด 19 รายการ และแจ้งเตือนผิด 60 รายการ')
    with b, st.container(border=True):
        st.subheader('Accuracy สูง ยังจับการยกเลิกได้น้อย')
        st.write('ทายว่าไม่ยกเลิกทุกคนก็ได้ Accuracy 76.19% แต่ตรวจพบผู้ยกเลิกไม่ได้เลย Decision Tree จับผู้ยกเลิกได้มากกว่า KNN ในการทดลองนี้ แต่ยังมีการแจ้งเตือนผิดจำนวนมาก')
        st.markdown('**Recall:** จับผู้ยกเลิกจริงได้กี่เปอร์เซ็นต์\n\n**Precision:** คนที่ทายว่าจะยกเลิก ยกเลิกจริงกี่เปอร์เซ็นต์\n\n**F1:** ประเมิน Precision และ Recall ร่วมกัน')
    with st.expander('วิธีทดลองและข้อจำกัด'):
        st.write('Train/Test แบบ stratify=y, random_state=42 ปรับพารามิเตอร์ด้วย GridSearchCV แบบ Stratified 5-Fold บน Train โดยเลือก F1 ของกลุ่มยกเลิก ทำการเติมค่า Encoding และ Scaling ภายใน Pipeline เพื่อป้องกัน Data Leakage')
        st.code('Decision Tree: max_depth=3, min_samples_leaf=1, class_weight="balanced"\nKNN: n_neighbors=5, weights="uniform", metric="manhattan"', language='text')
        st.write('โมเดลยังไม่แม่นยำเพียงพอสำหรับตัดสินใจแทนโรงแรม ข้อมูลสองกลุ่มไม่สมดุล Features ยังแยกสองกลุ่มไม่ชัด และผลทดสอบครั้งเดียวไม่รับประกันผลกับข้อมูลอนาคต คะแนนยังไม่ผ่านการปรับเทียบความน่าจะเป็น')

st.markdown('<div class="footer">StayWise · Hotel Analytics <span>จัดทำโดย ภูริณัฐ สมศรี</span></div>', unsafe_allow_html=True)
