# Benchmark de latence — german-credit, modèle v8

1000 appels par backend, après 10 appels de chauffe · x86_64 · Python 3.12.15

| Backend | P50 (ms) | P95 (ms) | P99 (ms) |
|---|---|---|---|
| sklearn_pipeline | 6.713 | 9.923 | 12.905 |
| onnx_python | 0.099 | 0.274 | 0.374 |
| onnx_batch_100 | 0.412 | 0.634 | 1.157 |

Accélération ONNX vs scikit-learn (P50, 1 ligne) : x67.5
