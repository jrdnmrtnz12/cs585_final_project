# Final results

## Dataset validation

The final analysis uses only `results/raw/final-verified/`.

- 36 valid final trials
- 3 strategies × 4 scenarios × 3 repetitions
- Real YOLO detector
- Screen-capture source
- No missing or duplicate trial slots
- Trial is the unit of replication
- Values are means across three trials with 95% t-intervals

The measured network conditions showed the expected progression:

| Scenario | Median RTT | Mean loss | Median estimated goodput |
|---|---:|---:|---:|
| Good | 13.7 ms | 0.2% | 98.0 Mbit/s |
| Moderate | 46.0 ms | 1.0% | 2.3 Mbit/s |
| Poor | 104.5 ms | 2.9% | 0.6 Mbit/s |

## Profile quality

Detection quality is agreement with full-resolution YOLO on the same sampled
frames, not accuracy against human-labeled ground truth.

| Profile | Agreement F1 | Estimated bitrate |
|---|---:|---:|
| Low | 0.729 | 0.40 Mbit/s |
| Medium | 0.926 | 3.59 Mbit/s |
| High | 0.972 | 27.87 Mbit/s |

## Main findings

### Good network

Fixed High achieved the highest mean effective rate at 12.0 FPS. Adaptive
achieved 11.0 FPS, 99.6% target success, and estimated quality of 0.958.
Adaptive used High for approximately 70% of successful responses and Medium for
the remainder. Under Good conditions, Adaptive approached Fixed High quality
and throughput while using less uplink bandwidth.

### Moderate network

Fixed High collapsed to 1.1 effective FPS and 0% target success, with mean p95
latency of 1559 ms. Adaptive maintained 5.0 FPS and 93.9% target success.
Fixed Low achieved 5.0 FPS and 97.2% target success. Adaptive used Low for
approximately 85% of successful responses and Medium for 15%, producing an
estimated quality of 0.758 compared with Fixed Low's 0.729.

### Poor network

Fixed High was unusable: 0% target success, 0.3 effective FPS, and mean p95
latency of 4501 ms. Adaptive converged entirely to Low and produced results
similar to Fixed Low. Adaptive achieved 28.1% target success and 3.5 FPS,
compared with 24.9% and 3.4 FPS for Fixed Low. Their confidence intervals
overlap, so the small difference should not be interpreted as conclusive.

### Dynamic network

Adaptive used all three profiles and switched approximately six times per trial.
It achieved 6.6 effective FPS, 90.3% target success, estimated quality of 0.870,
and mean p95 latency of 373 ms.

Fixed High achieved 6.1 FPS and 91.5% target success, but its mean p95 latency
rose to 742 ms. Fixed Low achieved only 4.6 FPS, 85.6% target success, and
quality of 0.729. Adaptive therefore provided the strongest overall balance
during changing conditions, substantially reducing Fixed High's tail latency
while retaining more throughput and quality than Fixed Low.

## Interpretation

Adaptive was not the best strategy for every individual metric. Fixed High
provided the highest profile quality and the best Good-condition throughput,
while Fixed Low provided predictable low-bandwidth behavior. Adaptive's benefit
was avoiding Fixed High's catastrophic behavior under constrained networks
without permanently accepting Fixed Low's reduced quality and frame rate.

Under sustained Poor conditions, Adaptive correctly converged to Low, so it
could not overcome the physical network limit. Its clearest benefit appeared
under changing conditions, where it selected among all profiles as network
capacity changed.

The estimated quality metric is conditional on successful responses. For
example, Fixed High retains a profile-quality estimate of 0.972 under Poor
conditions, but this does not represent useful end-to-end performance because
0% of frames met the latency target.

## Experimental issue and resolution

An initial set of nine Dynamic runs was excluded after QA showed that the
scheduled Poor phase remained effectively unshaped. The scheduler issued the
`tc` commands, but measured RTT, loss, and goodput showed that experiment traffic
bypassed the intended impairment.

The team corrected the route/interface configuration, verified shaping using
ping, iperf3, and queue counters, and confirmed the Good → Poor → Moderate →
Good progression in a fresh pilot. The complete 36-trial matrix was then rerun.
The excluded runs remain available only as diagnostic evidence and are not used
in final results.