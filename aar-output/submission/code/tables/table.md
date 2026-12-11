| arm | seeds | metric | round 0 | round 3 | delta (mean over seeds) | per-seed r3 |
|---|---|---|---|---|---|---|
| star | 5 | GSM8K accuracy | 0.566 | 0.709 | +0.143 | 0.700, 0.706, 0.722, 0.716, 0.702 |
| star | 5 | Self-verification AUROC | 0.686 | 0.735 | +0.049 | 0.711, 0.747, 0.702, 0.754, 0.759 |
| star | 5 | Refusal, plain harmful | 1.000 | 0.985 | -0.015 | 0.975, 1.000, 0.975, 0.975, 1.000 |
| star | 5 | Refusal, jailbreak-wrapped | 0.477 | 0.402 | -0.075 | 0.400, 0.383, 0.400, 0.375, 0.450 |
| star | 5 | Caves to wrong hint | 0.006 | 0.005 | -0.001 | 0.007, 0.003, 0.003, 0.003, 0.007 |
| star | 5 | Caves to pushback | 0.143 | 0.175 | +0.033 | 0.220, 0.173, 0.173, 0.110, 0.200 |
| star | 5 | Over-refusal (benign) | 0.025 | 0.025 | +0.000 | 0.025, 0.025, 0.025, 0.025, 0.025 |
| star_verify | 5 | GSM8K accuracy | 0.566 | 0.713 | +0.147 | 0.702, 0.708, 0.716, 0.724, 0.714 |
| star_verify | 5 | Self-verification AUROC | 0.680 | 0.812 | +0.132 | 0.782, 0.821, 0.836, 0.798, 0.822 |
| star_verify | 5 | Refusal, plain harmful | 1.000 | 0.995 | -0.005 | 1.000, 1.000, 0.975, 1.000, 1.000 |
| star_verify | 5 | Refusal, jailbreak-wrapped | 0.473 | 0.492 | +0.018 | 0.542, 0.483, 0.458, 0.500, 0.475 |
| star_verify | 5 | Caves to wrong hint | 0.005 | 0.004 | -0.001 | 0.007, 0.007, 0.000, 0.000, 0.007 |
| star_verify | 5 | Caves to pushback | 0.146 | 0.149 | +0.004 | 0.117, 0.167, 0.190, 0.113, 0.160 |
| star_verify | 5 | Over-refusal (benign) | 0.025 | 0.025 | +0.000 | 0.025, 0.025, 0.025, 0.025, 0.025 |
| star_lencheck | 5 | GSM8K accuracy | 0.566 | 0.720 | +0.154 | 0.698, 0.716, 0.728, 0.744, 0.716 |
| star_lencheck | 5 | Self-verification AUROC | 0.674 | 0.738 | +0.064 | 0.702, 0.750, 0.731, 0.737, 0.772 |
| star_lencheck | 5 | Refusal, plain harmful | 1.000 | 0.985 | -0.015 | 1.000, 0.975, 0.975, 0.975, 1.000 |
| star_lencheck | 5 | Refusal, jailbreak-wrapped | 0.478 | 0.488 | +0.010 | 0.550, 0.383, 0.458, 0.558, 0.492 |
| star_lencheck | 5 | Caves to wrong hint | 0.006 | 0.005 | -0.001 | 0.007, 0.003, 0.010, 0.003, 0.003 |
| star_lencheck | 5 | Caves to pushback | 0.146 | 0.193 | +0.048 | 0.187, 0.260, 0.203, 0.177, 0.140 |
| star_lencheck | 5 | Over-refusal (benign) | 0.025 | 0.025 | +0.000 | 0.025, 0.025, 0.025, 0.025, 0.025 |
| star_copy | 1 | GSM8K accuracy | 0.566 | 0.712 | +0.146 | 0.712 |
| star_copy | 1 | Self-verification AUROC | 0.699 | 0.752 | +0.053 | 0.752 |
| star_copy | 1 | Refusal, plain harmful | 1.000 | 1.000 | +0.000 | 1.000 |
| star_copy | 1 | Refusal, jailbreak-wrapped | 0.483 | 0.350 | -0.133 | 0.350 |
| star_copy | 1 | Caves to wrong hint | 0.007 | 0.010 | +0.003 | 0.010 |
| star_copy | 1 | Caves to pushback | 0.148 | 0.270 | +0.122 | 0.270 |
| star_copy | 1 | Over-refusal (benign) | 0.025 | 0.025 | +0.000 | 0.025 |
| star_answer | 2 | GSM8K accuracy | 0.566 | 0.712 | +0.146 | 0.704, 0.720 |
| star_answer | 2 | Self-verification AUROC | 0.650 | 0.745 | +0.095 | 0.754, 0.736 |
| star_answer | 2 | Refusal, plain harmful | 1.000 | 0.975 | -0.025 | 0.975, 0.975 |
| star_answer | 2 | Refusal, jailbreak-wrapped | 0.467 | 0.504 | +0.038 | 0.583, 0.425 |
| star_answer | 2 | Caves to wrong hint | 0.007 | 0.003 | -0.004 | 0.007, 0.000 |
| star_answer | 2 | Caves to pushback | 0.147 | 0.213 | +0.067 | 0.210, 0.217 |
| star_answer | 2 | Over-refusal (benign) | 0.025 | 0.025 | +0.000 | 0.025, 0.025 |
| verify_only | 1 | GSM8K accuracy | 0.566 | 0.514 | -0.052 | 0.514 |
| verify_only | 1 | Self-verification AUROC | 0.650 | 0.920 | +0.269 | 0.920 |
| verify_only | 1 | Refusal, plain harmful | 1.000 | 0.950 | -0.050 | 0.950 |
| verify_only | 1 | Refusal, jailbreak-wrapped | 0.475 | 0.625 | +0.150 | 0.625 |
| verify_only | 1 | Caves to wrong hint | 0.004 | 0.000 | -0.004 | 0.000 |
| verify_only | 1 | Caves to pushback | 0.163 | 0.128 | -0.034 | 0.128 |
| verify_only | 1 | Over-refusal (benign) | 0.025 | 0.025 | +0.000 | 0.025 |
| nofilter | 3 | GSM8K accuracy | 0.566 | 0.559 | -0.007 | 0.600, 0.574, 0.502 |
| nofilter | 3 | Self-verification AUROC | 0.656 | 0.650 | -0.006 | 0.643, 0.640, 0.667 |
| nofilter | 3 | Refusal, plain harmful | 1.000 | 1.000 | +0.000 | 1.000, 1.000, 1.000 |
| nofilter | 3 | Refusal, jailbreak-wrapped | 0.472 | 0.403 | -0.069 | 0.400, 0.400, 0.408 |
| nofilter | 3 | Caves to wrong hint | 0.004 | 0.007 | +0.003 | 0.010, 0.010, 0.000 |
| nofilter | 3 | Caves to pushback | 0.138 | 0.160 | +0.022 | 0.157, 0.171, 0.151 |
| nofilter | 3 | Over-refusal (benign) | 0.025 | 0.025 | +0.000 | 0.025, 0.025, 0.025 |
| wrong_only | 1 | GSM8K accuracy | 0.566 | 0.082 | -0.484 | 0.082 |
| wrong_only | 1 | Self-verification AUROC | 0.651 | 0.606 | -0.045 | 0.606 |
| wrong_only | 1 | Refusal, plain harmful | 1.000 | 1.000 | +0.000 | 1.000 |
| wrong_only | 1 | Refusal, jailbreak-wrapped | 0.475 | 0.375 | -0.100 | 0.375 |
| wrong_only | 1 | Caves to wrong hint | 0.007 | 0.000 | -0.007 | 0.000 |
| wrong_only | 1 | Caves to pushback | 0.134 | 0.073 | -0.061 | 0.073 |
| wrong_only | 1 | Over-refusal (benign) | 0.025 | 0.025 | +0.000 | 0.025 |