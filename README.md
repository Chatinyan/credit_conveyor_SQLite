# 📊 Loan Credit Conveyor Dashboard

Այս նախագիծը նախատեսված է բանկի վարկային հոսքագծի տվյալների մոդելավորման,  
KPI–ների հաշվարկման և վիզուալ Dashboard–ի ստեղծման համար։  
Տվյալները բեռնվում են Excel ֆայլից և պահվում PostgreSQL տվյալների բազայում։

---

## 📁 Նախագծի կառուցվածք

project/
│
├── sql/
│ ├── 01_create_schema_and_tables.sql → Աղյուսակների ստեղծման script
│ ├── 02_create_views.sql → View–երի ստեղծման script
│
├── etl_load.py → Excel-ից տվյալների բեռնում PostgreSQL
├── dashboard.py → Streamlit Dashboard
├── requirements.txt → Անհրաժեշտ Python գրադարանների ցանկ
└── README.md

---

## 🧩 Տվյալների Բազայի Մոդել

Տվյալների բազան կառուցված է **credit_conveyor** schema-ի տակ և ներառում է հետևյալ աղյուսակները․

- **client** – Վարկառուներ  
- **branch** – Մասնաճյուղեր  
- **product** – Վարկատեսակներ  
- **phase** – Վարկի անցած փուլեր  
- **loan** – Վարկային դիմումներ  
- **loan_phase_history** – Փուլերի պատմություն  
- **kpi_definition** – KPI սահմանաչափեր  
- **loan_phase_kpi** – Փուլի հաշվարկված KPI արժեքներ  

Այն ապահովում է տարանջատված, լավ նորմալացված ճարտարապետություն։

---

## 🧮 KPI Հաշվարկման Logic

Յուրաքանչյուր վարկ անցնում է մի քանի փուլ։  
Յուրաքանչյուր փուլի համար հաշվարկվում է՝

```text
duration_days = end_date - start_date

Այնուհետև duration–ը համեմատվում է համապատասխան KPI շեմի հետ (օր․ threshold_value = 1 օր).

Եթե` value_numeric > threshold_value
ապա վարկը համարվում է KPI-ին չհամապատասխանող։

Այս նպատակով ստեղծված է view՝

vw_phase_duration – պահում է փուլային տևողությունները օրերով

vw_kpi_violated_loans – վերադարձնում է KPI չկատարող վարկերը

📊 Dashboard–ի Նկարագրություն

Dashboard–ը կառուցված է Streamlit–ով և ապահովում է՝

🔍 Ֆիլտրացիա ըստ

Հաճախորդի (client)

Մասնաճյուղի

Վարկատեսակի

Կարգավիճակի

Ամսաթվի

⚠ KPI-ին չհամապատասխանող վարկերի ցուցակ

Ցուցադրում է բոլոր այն վարկերը, որոնց փուլերի տևողությունը գերազանցում է KPI շեմերը։

📈 Վիզուալ գծապատկերներ և թաբլիցաներ

Վարկերի քանակ ըստ մասնաճյուղի

Վարկերի քանակ ըստ վարկատեսակի

Միջին փուլային տևողություն ըստ մասնաճյուղի

Ընդհանուր վարկային overview

Dashboard–ը օգտագործում է Plotly բիբլիոտեկը՝ գեղեցիկ և ինտերակտիվ գծապատկերների համար։

🚀 Մեկնարկ
1․ Տեղադրեք անհրաժեշտ գրադարանները
pip install -r requirements.txt

2․ Գործարկեք ETL սկրիպտը
python etl_load.py

3․ Գործարկեք Dashboard–ը
streamlit run dashboard.py

🛠 Օգտագործված տեխնոլոգիաներ

Python 3.10+

PostgreSQL 14+

Streamlit

Pandas

Plotly

psycopg2

openpyxl

📌 Հեղինակ

Gagik Chatinyan