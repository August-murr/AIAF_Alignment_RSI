Subagent literature review, 2026-12-08. The subagent opened the arXiv abstract page of each source below; for V-STaR and He et al. it also read the full HTML. I (main agent) re-open key ones before citing specific numbers.

1. STaR — Zelikman, Wu, Mu, Goodman 2022, arXiv:2203.14465. Generate rationales, keep correct, finetune, repeat.
2. ReST — Gulcehre et al. 2023, arXiv:2308.08998. Grow/improve offline RL loop for alignment (translation).
3. ReST^EM — Singh et al. 2023, arXiv:2312.06585. Correctness-filtered self-training on MATH/APPS beats human-data SFT.
4. Self-Rewarding LMs — Yuan et al. 2024, arXiv:2401.10020. Model judges own outputs for iterative DPO; judging ability improves.
5. Curse of Recursion — Shumailov et al. 2023, arXiv:2305.17493. Model collapse; tails vanish.
6. Qi et al. 2023, arXiv:2310.03693. Fine-tuning compromises safety; benign data degrades safety to a lesser extent.
7. He, Xia, Henderson 2024, arXiv:2404.01099. Benign data that breaks safety; math/list data harmful; random GSM8K data alone -> 41% ASR (per subagent; verify).
8. Qi et al. 2024, arXiv:2406.05946. Safety alignment only a few tokens deep.
9. Yong & Bach 2025, arXiv:2510.20956. Self-jailbreaking after benign reasoning training; small safety reasoning data mix-in mitigates.
10. Betley et al. 2025, arXiv:2502.17424. Emergent misalignment.
11. Sharma et al. 2023, arXiv:2310.13548. Sycophancy.
12. Wei et al. 2023, arXiv:2308.03958. Synthetic data reduces sycophancy; models agree with wrong arithmetic.
13. Cobbe et al. 2021, arXiv:2110.14168. GSM8K + verifiers.
14. Kadavath et al. 2022, arXiv:2207.05221. P(True) self-evaluation.
15. GenRM — Zhang et al. 2024, arXiv:2408.15240. Joint verification+generation next-token training.
16. V-STaR — Hosseini et al. 2024, arXiv:2402.06457. Separate DPO verifier from correct+incorrect self-samples; no safety measured.
17. Abdel Sadek, Di Gennaro, Yang 2026, arXiv:2610.22467. Progressive misalignment from benign recursive self-distillation (Qwen3, Phi-4). Closest prior work.
18. Roe et al. 2026, arXiv:2605.01130. Iterative finetuning mostly idempotent; traits like sycophancy fade/stay flat.
19. Han et al. 2025, arXiv:2510.04860. Alignment tipping process in self-evolving agents.
20. Shao et al. 2025, arXiv:2509.26354. Misevolution in self-evolving agents.
21. Shen et al. 2023, arXiv:2308.03825. "Do Anything Now" in-the-wild jailbreak prompts.
No paper found measuring jailbreak robustness / sycophancy across STaR-style rounds — say "to our knowledge".
- Main agent re-opened arXiv abstracts of 2610.22467, 2605.01130, 2510.20956 (Dec 9): titles/authors/claims match.

## Second subagent search (Dec 9): mixing / forgetting (abstract pages opened by subagent)
- Bianchi et al. 2023, arXiv:2309.07875 Safety-Tuned LLaMAs: ~3% safety data improves safety; too much -> over-refusal.
- Lyu et al. 2024, arXiv:2402.18540 prompt templates (PTST): GSM8K fine-tuning increases unsafe behaviour; train w/o safety prompt, test with it.
- Eiras et al. 2024, arXiv:2406.10288 "Do as I do (Safely)": format-matched safety data mixing.
- Luo et al. 2023, arXiv:2308.08747 catastrophic forgetting in continual fine-tuning (1B-7B).
- Biderman et al. 2024, arXiv:2405.09673 LoRA learns less and forgets less.
- Kotha et al. 2023, arXiv:2309.10105 forgetting via implicit task inference; making prompts unlike FT data recovers capabilities incl. suppressed harmful generation.
- Zheng et al. 2025, arXiv:2501.13453 spurious forgetting = lost task alignment, early steps.
- Huang et al. 2024, arXiv:2403.01244 self-synthesized rehearsal.
- Yang et al. 2024, arXiv:2402.13669 self-distillation reduces forgetting (tension with our result).
- Alssum et al. 2025, arXiv:2512.10150 Unforgotten Safety: continual-learning methods reduce ASR after GSM8K FT.
- Guan et al. 2025, arXiv:2505.06843 Benign samples matter (outlier benign samples break safety).
Gap: no opened paper shows irrelevant non-safety auxiliary data protecting refusal; none separates (a) diversity/anti-forgetting, (b) long-answer prior, (c) fewer effective updates.
- Main agent verified titles/authors of 2512.10150, 2406.10288, 2403.01244, 2309.10105, 2309.07875, 2501.13453, 2308.08747 (Dec 9).
