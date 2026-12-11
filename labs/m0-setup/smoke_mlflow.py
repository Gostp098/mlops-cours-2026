"""Lab 0 smoke test — verify MLflow tracking and artifact logging."""
import mlflow

mlflow.set_tracking_uri("http://localhost:5000")
mlflow.set_experiment("smoke-test")

with mlflow.start_run(run_name="hello-mlops"):
    mlflow.log_metric("accuracy", 0.42)

    with open("hello.txt", "w") as f:
        f.write("hello mlops\n")

    mlflow.log_artifact("hello.txt")
