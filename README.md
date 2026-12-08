# StayWise — Streamlit

StayWise เป็นเว็บภาษาไทยสำหรับประเมินความเสี่ยงการยกเลิก สำรวจข้อมูลการจอง และดูผลทดสอบโมเดล

## ข้อมูลที่มีในระบบ

| ชุดข้อมูล | รายการ | การใช้งาน |
| --- | ---: | --- |
| ชุดข้อมูลโครงการ | 1,050 หลังลบแถวซ้ำ | ฝึกและทดสอบโมเดล ประเมินผลจากตัวแปร 6 ตัว |
| City Hotel · ลิสบอน | 79,330 | สำรวจการจองโรงแรมในเมือง |
| Resort Hotel · อัลการ์ฟ | 40,060 | สำรวจการจองรีสอร์ต |
| ตลาดโรงแรมโปรตุเกส · Eurostat | 36 เดือน | จำนวนคน-คืนของผู้พำนักในประเทศและต่างประเทศ ปี 2015–2017 |

หน้า **ภาพรวม** สรุปยอดจองของ City Hotel และ Resort Hotel พร้อมกราฟรายเดือน กดชื่อชุดข้อมูลผ่านปุ่มสำรวจเพื่อเปิดตัวกรองของโรงแรมนั้นได้ทันที หน้า **ประเมินการจอง** แสดงคะแนนในป็อปอัพเมื่อส่งแบบฟอร์ม หลังปิดยังดูเหตุผลจากโมเดลได้ที่หน้าประเมิน

ชุดข้อมูลตลาดใน `data/portugal_hotel_nights.csv` มาจาก Eurostat ตาราง `tour_occ_nim` เลือกประเทศ PT หน่วย NR และโรงแรมและที่พักประเภทเดียวกัน I551 ครอบคลุมมกราคม 2015 ถึงธันวาคม 2017 คอลัมน์ resident_nights, nonresident_nights และ total_nights ตรงกับ DOM, FOR และ TOTAL ตามลำดับ หน่วยเป็นคน-คืน เว็บไซต์อ่านไฟล์ในเครื่อง กรองตามปี และดาวน์โหลดผลที่เลือกได้ ใช้สถิติระดับประเทศเพื่อสำรวจฤดูกาล โดยโมเดลประเมินการจองยังใช้ชุดข้อมูลโครงการ [ข้อมูลต้นทาง Eurostat](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tour_occ_nim?lang=en&geo=PT&unit=NR&nace_r2=I551&sinceTimePeriod=2015-01&untilTimePeriod=2017-12)

เปิด **สำรวจข้อมูล** เพื่อเลือกชุดข้อมูล ประเภทห้อง ผลการจอง และช่วงวันที่เข้าพักเมื่อมีข้อมูลวันที่ กราฟและไฟล์ CSV ที่ดาวน์โหลดใช้ตัวกรองชุดเดียวกัน แต่ละชุดมีพจนานุกรมข้อมูลและจำนวนค่าว่าง

ข้อมูลเพิ่มเติมมาจาก *Hotel booking demand datasets* โดย Nuno Antonio, Ana de Almeida และ Luís Nunes เผยแพร่ภายใต้ [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) บันทึกการจองที่มีกำหนดเข้าพักตั้งแต่ 1 กรกฎาคม 2015 ถึง 31 สิงหาคม 2017 [บทความต้นฉบับ](https://doi.org/10.1016/j.dib.2018.11.126) · [ไฟล์ต้นทางจาก TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11)

ไฟล์ใน `data/` แบ่งตามค่า `hotel` และคงทุกแถวตามต้นทาง เลือกคอลัมน์สำหรับสำรวจ แปลงปี เดือน และวันเป็น `arrival_date` รวมคืนในสัปดาห์และสุดสัปดาห์เป็น `nights` และรวมผู้ใหญ่ เด็ก และทารกเป็น `guests` โดยคงค่าว่างเมื่อองค์ประกอบขาดหายไป เก็บรหัสห้อง เงื่อนไขมัดจำ กลุ่มตลาด และราคาห้องเฉลี่ยต่อวันตามแหล่งข้อมูล ค่า `cancelled` มาจาก `is_canceled` โมเดลในหน้าประเมินใช้เฉพาะชุดข้อมูลโครงการ

ภาพหัวเว็บจัดเก็บใน `assets/` [ภาพห้องพักจาก Pexels](https://www.pexels.com/photo/271624/)

## Deploy บน Streamlit Community Cloud

1. แตกไฟล์ ZIP
2. สร้าง GitHub repository ใหม่ แล้วอัปโหลด **ไฟล์ภายในโฟลเดอร์** staywise_streamlit ให้อยู่ที่ root ของ repository รวมโฟลเดอร์ `.streamlit` ด้วย ไม่อัปโหลด ZIP ทั้งก้อนหรือโฟลเดอร์ `.venv`
3. อัปโหลดไฟล์ Python, CSS, JSON, Excel และ requirements พร้อมโฟลเดอร์ `data/`, `assets/` และ `.streamlit/` ตามโครงสร้างเดิม
4. ไปที่ https://share.streamlit.io/ และเชื่อม GitHub
5. เลือก Create app แล้วเลือก repository และ branch ที่อัปโหลด
6. กำหนด Main file path เป็น `app.py` ถ้าอัปโหลดทั้งโฟลเดอร์แทน ให้ใช้ `staywise_streamlit/app.py`
7. ใน Advanced settings เลือก Python **3.12** แล้วกด Deploy อย่าปล่อยเป็น Python 3.14 สำหรับแพ็กเกจชุดนี้

ไม่ต้องใส่ Secrets หรือ API key แอปใช้โมเดลที่แนบมา ไม่ต้องมีเซิร์ฟเวอร์ Python แยก

เอกสารทางการ: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## เปิดบนเครื่องตัวเอง (Windows)

เปิด Terminal ในโฟลเดอร์โปรเจกต์ แล้วรัน:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

ถ้าติดตั้ง Python 3.12 เวอร์ชันเดียว สามารถใช้ `python` แทน `py -3.12`

## แก้ TypeError ตอน import Altair บน Python 3.14

หาก traceback มี `python3.14`, `StepKwds(TypedDict, closed=True)` และเกิด TypeError ตอน import Altair ให้ทำดังนี้:

1. อัปโหลด requirements.txt จากชุดนี้แทนไฟล์เดิมบน GitHub และ Commit
2. จด repository, branch, Main file path และ subdomain ของแอปเดิม
3. ใน Streamlit Cloud เลือก Delete app **ลบเฉพาะแอปที่ Deploy ไม่ลบ GitHub repository**
4. Create app ใหม่จาก repository เดิม ตั้ง Main file path เป็น app.py
5. เปิด Advanced settings และเลือก Python **3.12** ก่อนกด Deploy

การแก้ requirements.txt หรือ Reboot เพียงอย่างเดียวไม่เปลี่ยน Python ที่แอปใช้ ส่วน runtime.txt ไม่ใช่ตัวกำหนดเวอร์ชัน Python สำหรับ Community Cloud ให้เลือกใน Advanced settings

เวอร์ชันที่ทดสอบ: Python 3.12.14, Streamlit 1.50.0, Altair 5.5.0, pandas 2.2.3, openpyxl 3.1.5 และ typing_extensions 4.16.0 ทดสอบหน้าประเมิน ตัวอย่าง รีเซ็ต หน้ากราฟ 3 ชุด และหน้าผลโมเดลผ่าน ไม่ได้ทดสอบชุดนี้บน Python 3.14

เอกสารเปลี่ยน Python: https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/upgrade-python

## รายการไฟล์

| ไฟล์ | หน้าที่ |
| --- | --- |
| app.py | หน้าใช้งาน Streamlit |
| overview.py | หน้าแรก สรุปการจองและเปรียบเทียบโรงแรม |
| explorer.py | โหลด กรอง และแสดงชุดข้อมูลการจอง |
| market.py | กรอง แสดงกราฟ และส่งออกสถิติรายเดือนของ Eurostat |
| interface.py | ส่วนหัว การ์ดสรุป และตาราง |
| data/ | ข้อมูลโรงแรมในเมือง รีสอร์ต และสถิติคืนเข้าพักของโปรตุเกส |
| assets/ | ภาพห้องพักสำหรับส่วนหัว |
| style.css | สี ฟอนต์ และการจัดหน้า |
| model_utils.py | ตรวจข้อมูลและคำนวณผลจากต้นไม้จริง |
| model.json | Decision Tree ที่ฝึกและทดสอบไว้ |
| hotel_dataset.xlsx | Dataset ต้นฉบับ สำหรับหน้าสำรวจข้อมูล |
| train_model.py | ทำซ้ำการฝึกโมเดลนี้ |
| requirements.txt | Dependencies สำหรับ Deploy |
| requirements-training.txt | Dependencies เพิ่มเติมสำหรับฝึกใหม่ |
| .streamlit/config.toml | Theme ของแอป |

## โมเดลและการเตรียมข้อมูล

ชุดนี้ใช้โมเดลจากการทดลองล่าสุดในบทสนทนา ไม่ใช่ `hotel_model.pkl` ของโปรเจกต์เดิม ไม่ต้องนำ pickle เดิมมาใส่ทับ

ข้อมูลดิบ 1,062 แถว ลบแถวซ้ำทั้งแถว 12 แถว เหลือ 1,050 แถว ตัด booking_id ออกจาก Features ปรับหมวดหมู่ด้วย strip/lower เปลี่ยนค่าทศนิยมใน nights, guests และ special_requests เป็นค่าว่าง แล้วแบ่ง Train/Test แบบ Stratified 80/20, random_state=42 เติม Median และ Mode จาก Train เท่านั้น แล้ว One-Hot Encoding

Features: lead_days, nights, guests, special_requests, deposit_paid, room_type

Target: cancelled, 0 = ไม่ยกเลิก, 1 = ยกเลิก

Decision Tree: max_depth=3, min_samples_leaf=1, class_weight=balanced, random_state=42

พารามิเตอร์นี้ถูกเลือกจากการทดลอง GridSearchCV แบบ Stratified 5-Fold บน Train โดยใช้ F1 ของกลุ่มยกเลิก ในการวิเคราะห์ก่อนสร้างเว็บไซต์ สคริปต์ train_model.py ทำ GridSearchCV และบันทึกผลลง gridsearch_results.json ส่วนโมเดลที่แอปใช้เก็บอยู่ใน model.json

Test 210 รายการ: Accuracy 62.38%, Precision 34.07%, Recall 62.00%, F1 43.97%; Confusion Matrix [[100,60],[19,31]]

คะแนนความเสี่ยงเป็นคะแนนจากใบของต้นไม้ที่ถ่วงน้ำหนักคลาส ยังไม่ใช่ความน่าจะเป็นที่ผ่านการปรับเทียบ ไม่ควรตีความว่า 82 คะแนนเท่ากับโอกาสยกเลิก 82% ใช้เป็นข้อมูลประกอบการยืนยันการจองเท่านั้น

ไม่ต้องติดตั้ง scikit-learn เพื่อเปิดเว็บ เพราะส่งออกต้นไม้เป็น JSON และใช้ model_utils.py คำนวณแบบเดียวกัน จึงหลีกเลี่ยงปัญหา pickle ต่างเวอร์ชัน โดยตรวจความตรงกันกับผล scikit-learn ครบ 210 รายการทดสอบแล้ว

## ฝึกใหม่ (ทางเลือก)

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-training.txt
.venv\Scripts\python.exe train_model.py
```

อย่าเปลี่ยน Dataset หรือโมเดลโดยไม่อัปเดตสรุปจำนวนข้อมูลและผลการทดลองในหน้าแอป เพราะสรุปบางส่วนแสดงผลจากการทดลองชุดนี้

## แนวทางแก้ปัญหา

- `ModuleNotFoundError`: ตรวจว่า requirements.txt อยู่ใน repository และใช้ environment เดียวกับ Streamlit
- โมเดลไม่พร้อม: ตรวจว่ามี model.json และ model_utils.py อยู่ข้าง app.py
- เปิดหน้าข้อมูลไม่ได้: ตรวจว่า hotel_dataset.xlsx มีชีต Raw_Data
- ถ้าใช้ repository เดิม: แทน app.py และ requirements.txt แล้วเพิ่มไฟล์ประกอบทั้งหมดจากชุดนี้
- ไม่ควรอัปโหลด `.venv` ขึ้น GitHub
