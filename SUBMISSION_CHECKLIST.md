# Final submission checklist

## Submit to the course portal

- `paper/main.pdf` — the only authoritative paper.
- Public repository URL: https://github.com/Rohit-Agarwal11/Niftybees-Price-NAV-Early-Warning

## Reviewer entry points

1. Read `README.md` for the research question, headline findings and commands.
2. Run `python scripts/27_verify_two_etf_results.py` for a fast check of the
   second-ETF and joint-capacity claims.
3. Run `python run_all.py` for full reproduction with pinned dependencies.
4. Open `notebooks/ETF_Project_Complete_Steps_1_to_8.ipynb` for notebook-based
   inspection; the historical filename is retained, and its final section now
   contains the two-ETF extension.
5. Use `REPRODUCIBILITY.md` to map each paper table to exact output files.
6. Use `MANIFEST_SHA256.txt` to confirm file integrity.

## Identity checks

- NIFTYBEES: AMFI scheme code 140084, ISIN INF204KB14I2.
- SBI ETF Nifty 50: AMFI scheme code 135106, ISIN INF200KA1FS1.
- SBI NSE source-symbol transition: SETFNIF50 to SBINIFTY50.

## Final manual checks before submission

- Confirm the GitHub repository is public while the evaluator needs access.
- Confirm GitHub displays only `paper/main.pdf` in the `paper/` folder.
- Open the PDF from GitHub once and test the repository URL visually.
