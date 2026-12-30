import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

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

# Fico bucket graph
fig, (ax1, ax2) = plt.subplots(1, 2, figsize = (8, 4.5))

#left panel: default rate (%)
b1 = ax1.bar(df_fico["fico_bucket"], df_fico["default_rate"])
ax1.bar_label(b1, fmt="%.1f%%", padding = 3, fontsize = 8.5)
ax1.set_title("Default Rate by Fico Band")
ax1.set_xlabel("FICO Bucket")
ax1.set_ylabel("Default Rate (%)")
ax1.set_ylim(0, df_fico["default_rate"].max() * 1.15)

# right panel: share of total loans vs share of total defaults
x = range(len(df_fico))
width = 0.34
gap = 0.06

b2_loans = ax2.bar([i - width / 2 - gap / 2 for i in x], df_fico["loan_share_pct"], width=width, label = "Loan Share %") 
b2_defs = ax2.bar([i + width / 2 + gap / 2 for i in x], df_fico["default_share_pct"], width=width, label = "Default share %")

ax2.set_xticks(list(x))
ax2.set_xticklabels(df_fico["fico_bucket"])
ax2.set_title("Volume Share vs. Default Share")
ax2.set_xlabel("FICO Bucket")
ax2.set_ylabel("Share of Portfolio (%)")
ax2.set_ylim(0, max(df_fico["loan_share_pct"].max(), df_fico["default_share_pct"].max()) * 1.18)
ax2.bar_label(b2_loans, fmt="%.2f%%", padding = 1, fontsize = 5.5)
ax2.bar_label(b2_defs, fmt="%.2f%%", padding = 1, fontsize = 5.5)
ax2.legend()

fig.suptitle("FICO Risk Rate vs. Portfolio Concentration (LendingClub)", fontsize=12, fontweight="bold")
fig.text(0.01, 0.01, "Note: <650 band contains 231 loans; small sample sizes warrant caution.", fontsize=8)

plt.tight_layout(rect=[0, 0.04, 1, 0.94])
fig.savefig("fico_risk.png",dpi=150)
plt.close(fig)

# DTI bucket graph
fig, ax = plt.subplots(figsize = (8, 4.5))
bars = ax.bar(df_dti["dti_bucket"], df_dti["default_rate"])
ax.set_title("Default Rate by DTI Band")
ax.set_xlabel("DTI Bucket")
ax.set_ylabel("Default Rate (%)")
ax.bar_label(bars, fmt="%.1f%%", padding = 3, fontsize = 8.5)
ax.set_ylim(0,df_dti["default_rate"].max() * 1.15)

fig.text(0.01, 0.01, "Note: 100+ category contains only 535 loans, small sample may skew results", fontsize = 8)

plt.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig("dti_risk.png",dpi=150)
plt.close(fig)

# Loan purpose graph
fig, (ax1, ax2) = plt.subplots(1,2, figsize = (13, 6.2), sharey = True)

# let panel: default rate (%)
b1 = ax1.barh(df_purpose["purpose"], df_purpose["default_rate"])
ax1.bar_label(b1, fmt="%.1f%%", padding = 3, fontsize = 8.5)
ax1.set_title("Default Rate by Loan Purpose")
ax1.set_xlabel("Default Rate (%)")
ax1.set_ylabel("Purpose")
ax1.set_xlim(0, df_purpose["default_rate"].max() * 1.15)

# right panel: loan share % vs default share %
y = range(len(df_purpose))
height = 0.34
gap = 0.06

b2_loans = ax2.barh([i - height / 2 - gap / 2 for i in y], df_purpose["loan_share_pct"], height=height, label="Loan Share %")
b2_defs = ax2.barh([i + height / 2 + gap / 2 for i in y], df_purpose["default_share_pct"], height=height, label="Default Share %")

ax2.set_yticks(list(y))
ax2.set_yticklabels(df_purpose["purpose"])
ax2.set_title("Volume Share vs. Default Share")
ax2.set_xlabel("Share of Portfolio (%)")
ax2.set_xlim(0, max(df_purpose["loan_share_pct"].max(), df_purpose["default_share_pct"].max()) * 1.15)
ax2.bar_label(b2_loans, fmt="%.2f%%", padding = 1, fontsize = 7)
ax2.bar_label(b2_defs, fmt="%.2f%%", padding = 1, fontsize = 7)
ax2.legend()

fig.suptitle("Loan Purpose: Default Rate vs Portfolio and Default Share", fontsize=12.5, fontweight="bold")
fig.text(0.01, 0.01, "Note: Debt consolidation drives majority of defaults, although only marginally more than its volume would suggest (61.38% of defaults, 57.97% of volume). Small Business loans have highest default rate (29.86%).", fontsize = 8)

plt.tight_layout(rect=[0, 0.04, 1, 0.94])
fig.savefig("purpose_risk.png",dpi=150)
plt.close(fig)



print("Saved fico_risk.png, dti_risk.png and purpose_risk.png")



