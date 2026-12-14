from __future__ import annotations

from agents.model import MockModel


def test_pipeline_question_selects_evidence_tools():
    assert MockModel().plan("why did the pipeline fail?") == [
        "airflow_get_task_logs",
        "dbt_get_run_results",
        "k8s_get_events",
    ]


def test_dbt_question_selects_dbt_tools():
    assert MockModel().plan("show dbt models") == [
        "dbt_get_run_results",
        "dbt_list_models",
    ]
