import sqlite3
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

# Matches your exact filename in the credit_risk_mvp folder
conn = sqlite3.connect("credit_risk_portfolio v0.1.db")

query1 = """
SELECT
    CASE
        WHEN fico_n < 650 THEN '<650'
        WHEN fico_n < 700 THEN '650-699'
        WHEN fico_n < 750 THEN '700-749'
        WHEN fico_n < 800 THEN '750-799'
        ELSE '800+'
    END AS fico_bucket,
    COUNT(*) AS total_loans,
    SUM("default") AS default_count,
    ROUND(100.0 * AVG("default"), 2) AS default_rate,
    AVG(fico_n) AS avg_fico
FROM LC_loans_raw
GROUP BY fico_bucket
ORDER BY avg_fico ASC;
"""

query2 = """
select 	(case when dti_n < 10 then '<10' 
		when dti_n < 20 then '10-20'
		when dti_n < 30 then '20-30'
		when dti_n < 50 then '30-50'
		when dti_n < 100 then '50-100'
		else '100+' end) as dti_bucket,
	count(*) as total_loans, 
	sum("default") as default_count,
	round( 100.0*avg("default"),2) as default_rate,
	avg(dti_n) as average_dti
from LC_loans_raw
group by dti_bucket
order by average_dti ASC
"""

query3 = """
select purpose,
	count(*) as total_loans, 
	sum("default") as default_count,
	round(100.0* avg("default"),2) as default_rate
from LC_loans_raw
group by purpose
order by default_rate desc
"""

df_fico = pd.read_sql_query(query1, conn)

df_dti = pd.read_sql_query(query2, conn)

df_purpose = pd.read_sql_query(query3, conn) 

df_purpose["loan_share_pct"] = (100*df_purpose["total_loans"] / df_purpose["total_loans"].sum()).round(2)
df_purpose["default_share_pct"] = (100*df_purpose["default_count"] / df_purpose["default_count"].sum()).round(2)

df_fico["loan_share_pct"] = (100*df_fico["total_loans"] / df_fico["total_loans"].sum()).round(2)
df_fico["default_share_pct"] = (100*df_fico["default_count"] / df_fico["default_count"].sum()).round(2)

df_dti["loan_share_pct"] = (100*df_dti["total_loans"] / df_dti["total_loans"].sum()).round(2)
df_dti["default_share_pct"] = (100*df_dti["default_count"] / df_dti["default_count"].sum()).round(2)

conn.close()


print(df_fico)
print(df_dti)
print(df_purpose)