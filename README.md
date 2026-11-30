# Inference Batching

A discrete-event simulation of dynamic batching for a single inference worker. It measures how queueing, batch wait, and padding affect request latency under bursty arrivals.

```sh
python simulate.py
```

The simulator sends the same 1,000 seeded requests through each policy. Request lengths vary from 16 to 128 tokens. A batch starts when it fills or its oldest request reaches the wait deadline. Service time depends on batch size and longest sequence length. The worker handles batches serially.

| Policy | Mean latency | p95 latency | Requests over 25 ms | Padding tokens |
| --- | ---: | ---: | ---: | ---: |
| Single request | 18.96 ms | 63.40 ms | 262 | 0 |
| Up to 4, wait up to 2 ms | 6.42 ms | 10.99 ms | 0 | 18,512 |
| Up to 8, wait up to 6 ms | 9.07 ms | 12.35 ms | 0 | 30,400 |

The four-request policy has the lowest p95 for this workload. Waiting longer reduced worker utilization but increased request latency and padding. The timings come from a synthetic service-time model. They do not represent measurements from an inference server or GPU. The model omits continuous batching, streaming, and KV cache behavior.
