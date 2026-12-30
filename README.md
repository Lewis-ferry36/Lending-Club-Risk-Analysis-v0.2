# Lending Club credit and risk analysis (v0.2)



Compares default rates against each group's share of total loans and share of total defaults, showing which buckets actually drive the bulk of defaults versus those that are just high-rate or tiny edge cases



Empirical SQL and Python risk-segmentation analysis of \~1.35 million Lending Club loan records ('LC\_loans\_raw' in SQLite). Using credit score (FICO), debt-to-income (DTI) ratio, and loan purpose to compare and examine how defaults and adverse credit event rates vary across risk bands, where total loss volume concentrates relative to portfolio exposure, and how to handle thin, low-volume segments without over-interpreting noise.

* Note: Based on historical Lending Club loan data pulling from local SQLite database 'credit_risk_portfolio v0.1.db'. Exact risk bucket cut-offs and default definitions are set in the SQL and plotting scripts.


## Project Structure:

* **'pull\_data.py'** - Connects to 'credit\_risk\_portfolio v0.1.db', runs aggregated SQL risk queries for FICO, DTI, and loan purpose, computes loan-volume share and default-share percentages and prints summary tables. 
* **'risk\_plot.py'** -  As above but we swap printing of summary tables for Matplotlib graphs (`fico\_risk.png`, `dti\_risk.png`, `purpose\_risk.png`) each focusing on a key factor and its relationship to default rates. 



* **'fico\_risk.png'** - Side by side comparison of default rate and share of volume versus share of total defaults across FICO score buckets.
* **'dti\_risk.png'** - Simple chart showing default rate across different DTI buckets.
* **'purpose\_risk.png'** - Similar comparison of default rate and default volume versus share of volume but segmented by stated loan purpose.



## Key Takeaways

* **Risk monotonicity vs. loss concentration (FICO):** Default rates drop steadily from **32.0%** (when FICO <650) to **6.4%** for prime borrowers (FICO 800+), while total defaults concentrate heavily in the core 650-699 segment (**72.08%** default share versus **61.01%** loan share). Given its majority share of total volume, breaking down this band into small segments would be very warranted in further analysis. Otherwise this suggests FICO score is generally working as a good metric for repayment reliability.


* **DTI risk curve** Default rates rise monotonically through until 30-50 (\~29.2%) functionally levelling off above this before unexpectedly dipping when we reach 100+. This could be due to borrowers temporarily experiencing a large drop in income (i.e. job loss) but having savings to rely on before bouncing back to a lower debt-to-income bucket. Although with a relatively small proportion of total loans (only 535) the difference between a 26.7%-29.3% default rate is approximately \~14 loans, observed default rates could vary quite dramatically from sample to sample and so expected default rates could be much higher in reality.


* **Rate vs. exposure (Loan Purpose):** Small Business loans carry the highest default rate (**29.86%**) but represent a relatively low proportion of total loan volume (**1.16%** of loans), whereas debt consolidation drives the majority of both exposure (**57.97%** of loans) and losses (**61.38%** of defaults) in this sample.

## How to run

The SQLite database ('credit_risk_portfolio v0.1.db') is excluded from the repository due to file size, so the pre-generated charts ('fico_risk.png', 'dti_risk.png', and 'purpose_risk.png') and summary metrics in the README are included directly.

With a local copy of 'credit_risk_portfolio v0.1.db' containing 'LC_loans_raw' in the project folder, you can re-run the scripts in order:

```powershell
python pull_data.py
python risk_plot.py




