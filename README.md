# Loan Credit Conveyor (SQLite version)

Այս project-ը վարկային հոսքագծի (credit conveyor) վիզուալ վերլուծության dashboard է՝
կառուցված **Python + Streamlit + SQLite** տեխնոլոգիաներով։

- Excel ֆայլից (`CreditConveyor Data.xlsx`) տվյալները ներմուծվում են SQLite բազա (`credit_conveyor.db`)
- ETL մասը իրականացնում է `etl_load.py` ֆայլը
- Վիզուալ dashboard-ը աշխատում է `dashboard.py`-ով

PostgreSQL **պահանջվող չէ**, ամբողջը աշխատում է տեղական SQLite բազայի վրա։

## Տեղային запуск (առանց Docker)

```bash
python etl_load.py          # ստեղծում է credit_conveyor.db բազան
streamlit run dashboard.py  # բացում է վիզուալ dashboard–ը
