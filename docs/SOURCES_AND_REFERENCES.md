# Data sources and research references

## Official data sources

1. National Stock Exchange of India. Security-wise price, volume and deliverable-position data. https://www.nseindia.com/report-detail/eq_security
2. Association of Mutual Funds in India. Historical NAV download. https://www.amfiindia.com/net-asset-value/nav-download
3. NSE Indices. Historical index reports. https://www.niftyindices.com/reports
4. National Stock Exchange of India. Historical index data, including India VIX. https://www.nseindia.com/reports-indices-historical-index-data
5. Securities and Exchange Board of India. Master Circular for Mutual Funds, NAV disclosure requirements, 2026. https://www.sebi.gov.in/legal/master-circulars.html
6. Association of Mutual Funds in India. Scheme Summary Document: SBI ETF Nifty 50, scheme code 135106, ISIN INF200KA1FS1. https://portal.amfiindia.com/spages/SSD_9357.pdf

## Second-ETF identity reconciliation

SBI ETF Nifty 50 is treated as one fund across the source-symbol transition
from `SETFNIF50` through 29-Oct-2026 to `SBINIFTY50` from 30-Oct-2026. The
mapping is accepted only because scheme name, AMFI code 135106 and ISIN
INF200KA1FS1 reconcile. Raw NSE files and untouched AMFI downloads are retained
under `data/raw/sbinifty50_market/` and `data/raw/sbinifty50_nav/`.

## Academic references

1. Reddy, Y. V., & Dhabolkar, P. (2020). Pricing Efficiency of Exchange Traded Funds in India. *Organizations and Markets in Emerging Economies, 11*(1), 244–268. https://doi.org/10.15388/omee.2020.11.33
2. Goel, G., & Ahluwalia, E. (2021). Do pricing efficiencies in Indian equity ETF market impact its performance? *Global Finance Journal, 49*, 100654. https://doi.org/10.1016/j.gfj.2021.100654
3. Petajisto, A. (2017). Inefficiencies in the Pricing of Exchange-Traded Funds. *Financial Analysts Journal, 73*(1), 24–54. https://doi.org/10.2469/faj.v73.n1.7
4. Hilliard, J. (2014). Premiums and discounts in ETFs: An analysis of the arbitrage mechanism in domestic and international funds. *Global Finance Journal, 25*(2), 90–107.
5. Bae, K., & Kim, D. (2020). Liquidity risk and exchange-traded fund returns, variances, and tracking errors. *Journal of Financial Economics, 138*(1), 222–253. https://doi.org/10.1016/j.jfineco.2019.02.012
6. Rappoport, D. E., & Tuzun, T. (2020). Arbitrage and Liquidity: Evidence from a Panel of Exchange Traded Funds. *Finance and Economics Discussion Series 2020-097*. https://doi.org/10.17016/FEDS.2020.097
7. Ben-David, I., Franzoni, F., & Moussawi, R. (2018). Do ETFs Increase Volatility? *Journal of Finance, 73*(6), 2471–2535. https://doi.org/10.1111/jofi.12727
8. Pan, K., & Zeng, Y. (2019). ETF Arbitrage Under Liquidity Mismatch. SSRN Working Paper 2895478. https://doi.org/10.2139/ssrn.2895478
9. Saito, T., & Rehmsmeier, M. (2015). The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets. *PLOS ONE, 10*(3), e0118432. https://doi.org/10.1371/journal.pone.0118432
10. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On Calibration of Modern Neural Networks. *Proceedings of ICML 2017*, 1321–1330. https://proceedings.mlr.press/v70/guo17a.html
11. Rudin, C. (2019). Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead. *Nature Machine Intelligence, 1*, 206–215. https://doi.org/10.1038/s42256-019-0048-x
12. Cerqueira, V., Torgo, L., & Mozetič, I. (2020). Evaluating time series forecasting models: An empirical study on performance estimation methods. *Machine Learning, 109*, 1997–2028. https://doi.org/10.1007/s10994-020-05910-7
13. Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *The Annals of Statistics, 17*(3), 1217–1241. https://doi.org/10.1214/aos/1176347265
14. Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association, 102*(477), 359–378. https://doi.org/10.1198/016214506000001437
15. Niculescu-Mizil, A., & Caruana, R. (2005). Predicting good probabilities with supervised learning. *Proceedings of the 22nd International Conference on Machine Learning*, 625–632. https://doi.org/10.1145/1102351.1102430
16. Shanmugham, R., & Zabiulla. (2012). Pricing Efficiency of Nifty BeES in Bullish and Bearish Markets. *Global Business Review, 13*(1), 109–121. https://doi.org/10.1177/097215091101300107
17. Tripathi, V., & Sethi, A. (2022). An Evaluation of the Tracking Performance of Exchange Traded Funds (ETFs): The Case of Indian Index ETFs. *Vision: The Journal of Business Perspective, 26*(3). https://doi.org/10.1177/0972262921996485
18. Lakshmi, V. D. M. V. (2022). Do Exchange Traded Funds in India Have Tracking and Pricing Efficiency? *Advances in Decision Sciences, 26*(2), 1–25. https://doi.org/10.47654/v26y2022i2p1-25
19. Dahiya, M., & Warne, D. P. (2026). Arbitrage opportunities in exchange traded funds: evidence from Nippon Life India Asset Management Limited. *International Journal of Diplomacy and Economy, 12*(2), 219–233. https://doi.org/10.1504/IJDIPE.2026.152677
