from evals.runner import EvalRunner


def test_guardrail_eval_suite():
    runner = EvalRunner()
    report = runner.run_guardrail_suite("evals/datasets/guardrails.json")
    assert report.total == 3
    assert report.pass_rate >= 0.66  # At least 2/3 should pass


def test_eval_report_save(tmp_path):
    runner = EvalRunner()
    report = runner.run_guardrail_suite("evals/datasets/guardrails.json")
    path = runner.save_report(report, output_dir=str(tmp_path))
    assert path.endswith(".json")
