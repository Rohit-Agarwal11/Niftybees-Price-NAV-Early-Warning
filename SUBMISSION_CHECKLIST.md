# Final submission checklist

## Submit to the course portal

- `paper/main.pdf` — verified final three-ETF manuscript with the common-feature classifier-transfer robustness extension.
- Public repository URL: https://github.com/Rohit-Agarwal11/Niftybees-Price-NAV-Early-Warning
- Final PDF SHA-256: `7a115350ee411f6e168afae3a3f5fae2ae8e939b49c996b8e8cda8c97e5b8d0d`
- Format: six-page US Letter, two columns, with the abstract and index terms beginning in the left column below the full-width title/author block, matching the supplied 17A-V2 layout.

## Reviewer entry points

1. Read `README.md` for the research question, headline findings and commands.
2. Read `docs/archive/PHASE6_LIMITATION_REDUCTION.md` for the limitation-to-evidence map and `docs/archive/PHASE5_SUBMISSION_AUDIT.md` for the prior paper/repository consistency check.
3. Run `python scripts/51_verify_common_feature_transfer.py` for a fast check of the BANKBEES classifier-transfer and tuning-free claims.
4. Run `python run_all.py --verify-only`, then `python run_all.py` for full analytical reproduction with pinned dependencies.
5. Open `notebooks/ETF_Project_Complete_Steps_1_to_8.ipynb` for notebook-based inspection of the original modeling workflow. The BANKBEES rule, dependence and common-feature classifier extensions are executable in scripts 41–51 and are included in `run_all.py`.
6. Use `REPRODUCIBILITY.md` to map each paper table to exact output files.
7. Use `docs/source_register.csv` and `docs/THIRD_ETF_RESULTS.md` for the three-ETF source identity record.
8. Use `MANIFEST_SHA256.txt` for the complete committed-file snapshot and the PDF hash above for the exact submission manuscript.

## Identity checks

- NIFTYBEES: AMFI scheme code 140084, ISIN INF204KB14I2.
- SBI ETF Nifty 50: AMFI scheme code 135106, ISIN INF200KA1FS1.
- SBI NSE source-symbol transition: SETFNIF50 to SBINIFTY50.
- `CITATION.cff` uses the exact final three-ETF title and version 3.0.0 metadata.

## Automated and manual verification

- GitHub Actions workflow `.github/workflows/reproducibility.yml` installs pinned dependencies and runs `python run_all.py --verify-only` on pushes and pull requests to `main`.
- Public clone access, fast verification and the complete clean-clone run passed in Phase 4.
- Run `python scripts/35_build_phase3_evidence.py` and confirm `status: PASS` in `outputs/Phase3_Evidence_Audit.json`.
- Confirm the Phase 6 pull request and post-merge workflow are green.
- Confirm the GitHub repository is public while the evaluator needs access.
- Confirm GitHub displays only `paper/main.pdf` and `paper/phase3_main.tex` in the `paper/` folder.
- Open the PDF from GitHub and test the repository hyperlink.
- Verify the three author email addresses, title and AI-use declaration.
- Do not describe the preceding-NAV stress test as observed historical release timing.
- Do not describe basis-point gap differences as returns or executable profits.
