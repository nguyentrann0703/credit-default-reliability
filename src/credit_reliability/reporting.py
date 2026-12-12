from pathlib import Path


def write_report(output, manifest, metrics, stability):
    lines = ['# CPU preparation run — feasibility only','',
        f"Mode: {manifest['mode']}; protocol remains proposed. Final test scored: {manifest['test_scored']}.",
        f"Elapsed: {manifest['elapsed_seconds']:.2f} seconds; peak process RSS: {manifest['max_rss_bytes']} bytes.",
        '','Metrics are development diagnostics, not scientific findings or a model selection result.','',
        '```csv',metrics.to_csv(index=False).strip(),'```','','```csv',stability.to_csv(index=False).strip(),'```','',
        'Two pilot resamples do not meet the ≥5-seed main requirement. Approximate SHAP uses a tiny fixed panel;',
        'additivity alone does not certify convergence. Isotonic may overfit small calibration samples.',
        'Customer rows/predictions/SHAP values and membership IDs are local artifacts; commit aggregates only.','']
    (Path(output)/'report.md').write_text('\n'.join(lines))
