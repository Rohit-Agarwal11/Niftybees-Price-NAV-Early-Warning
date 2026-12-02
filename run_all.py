"""Reproduce analytical evidence. Legacy report builders are not run."""
import argparse
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parent
CORE=['01_merge_and_audit_data.py','02_build_leakage_safe_dataset.py','03_train_and_evaluate_models.py','07_walk_forward_validation.py','08_block_bootstrap_uncertainty.py','09_label_sensitivity.py','10_alert_budget_sensitivity.py','11_feature_group_ablation.py','12_temporal_shift_diagnostics.py','15_dislocation_size_analysis.py','16_nav_timing_stress_test.py','17_operational_timeline_figure.py','18_gradient_boosting_comparison.py','20_online_alert_policy.py','21_tuning_sensitivity.py','22_prepare_second_etf_data.py','23_second_etf_external_validation.py','24_second_etf_online_policy.py','25_multi_etf_capacity_policy.py','04_make_report_figures.py']
SUPPLEMENT=[('28_sbi_paired_bootstrap.py','outputs/SBINIFTY50_Walk_Forward_Predictions.csv','--output','outputs/SBI_Paired_Bootstrap_Results.csv'),('30_verify_classifier_cutoffs.py','--fund','ETF'),('30_verify_classifier_cutoffs.py','--fund','SBINIFTY50'),('31_corrected_nav_delay_stress.py','--fund','both'),('32_current_only_workload_audit.py',)]
CHECKS=[('05_verify_reported_results.py',),('27_verify_two_etf_results.py',),('29_verify_review_supplement.py','.'),('33_verify_features_and_rules.py',),('34_verify_final_evidence.py',)]
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group()
    group.add_argument('--verify-only',action='store_true');group.add_argument('--supplement-only',action='store_true')
    a=p.parse_args()
    steps=[] if a.verify_only or a.supplement_only else [(s,) for s in CORE]
    if not a.verify_only:steps+=SUPPLEMENT
    steps+=CHECKS
    for step,*args in steps:
        print(f'=== Running {step} ===',flush=True)
        subprocess.run([sys.executable,str(ROOT/'scripts'/step),*args],cwd=ROOT,check=True)
    print('Requested reproduction checks completed successfully.')
