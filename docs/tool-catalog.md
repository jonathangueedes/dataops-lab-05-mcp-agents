# Tool catalog

All tools are read-only. Offline stubs are used when no endpoint is configured.

| Tool | Domain | Purpose |
|---|---|---|
| `aws_list_buckets` | AWS Emulator | List buckets |
| `aws_get_object_metadata` | AWS Emulator | Head object |
| `aws_list_queues` | AWS Emulator | List SQS queues |
| `aws_describe_cluster` | AWS Emulator | Describe EMR cluster |
| `aws_get_execution_status` | AWS Emulator | Step Functions status |
| `dbt_list_models` | dbt | List models from manifest |
| `dbt_get_model_sql` | dbt | Read compiled model SQL |
| `dbt_get_run_results` | dbt | Read run results |
| `airflow_list_dags` | Airflow | List DAGs |
| `airflow_get_dag_status` | Airflow | DAG status |
| `airflow_get_task_logs` | Airflow | Task logs |
| `k8s_list_pods` | Kubernetes | List pods |
| `k8s_get_events` | Kubernetes | List events |
| `git_status` | Git | Working tree status |
| `git_recent_commits` | Git | Recent commits |

## Agents

- `pipeline_copilot` — explains a pipeline failure using Airflow logs, dbt results, and K8s events.
- `incident_triage` — similar triage with a different default scope.

Both use `MockModel` for deterministic tool selection and call tools only through the gateway.
