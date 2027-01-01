# Sources
part: Get hired
blurb: Papers and pages behind this volume, and its limits.

## Papers

I downloaded these, and checked the figures I quote from them.

| Topic | Papers |
|---|---|
| Scale | [Kaplan](https://arxiv.org/abs/2001.08361), [Chinchilla](https://arxiv.org/abs/2203.15556), [μP](https://arxiv.org/abs/2203.03466), [Mirage](https://arxiv.org/abs/2304.15004) |
| Distributed | [ZeRO](https://arxiv.org/abs/1910.02054), [Megatron-LM](https://arxiv.org/abs/1909.08053), [GPipe](https://arxiv.org/abs/1811.06965), [FSDP](https://arxiv.org/abs/2304.11277) |
| Inference | [FlashAttention](https://arxiv.org/abs/2205.14135), [vLLM](https://arxiv.org/abs/2309.06180), [Speculative decoding](https://arxiv.org/abs/2211.17192), [Medusa](https://arxiv.org/abs/2401.10774), [GQA](https://arxiv.org/abs/2305.13245), [GPTQ](https://arxiv.org/abs/2210.17323), [AWQ](https://arxiv.org/abs/2306.00978), [SmoothQuant](https://arxiv.org/abs/2211.10438), [DistServe](https://arxiv.org/abs/2401.09670) |
| Designs | [Switch](https://arxiv.org/abs/2101.03961), [Mixtral](https://arxiv.org/abs/2401.04088), [DeepSeek-V3](https://arxiv.org/abs/2412.19437), [RoPE](https://arxiv.org/abs/2104.09864), [Ring Attention](https://arxiv.org/abs/2310.01889), [StreamingLLM](https://arxiv.org/abs/2309.17453), [S4](https://arxiv.org/abs/2111.00396), [Mamba](https://arxiv.org/abs/2312.00752) |
| Reasoning | [PPO](https://arxiv.org/abs/1707.06347), [GRPO](https://arxiv.org/abs/2402.03300), [DeepSeek-R1](https://arxiv.org/abs/2501.12948), [InstructGPT](https://arxiv.org/abs/2203.02155), [DPO](https://arxiv.org/abs/2305.18290), [Constitutional AI](https://arxiv.org/abs/2212.08073), [Test-time compute](https://arxiv.org/abs/2408.03314), [Verify step by step](https://arxiv.org/abs/2305.20050), [AlphaZero](https://arxiv.org/abs/1712.01815) |
| Understanding | [Superposition](https://arxiv.org/abs/2209.10652), [Grokking](https://arxiv.org/abs/2201.02177), [Progress measures](https://arxiv.org/abs/2301.05217), [ROME](https://arxiv.org/abs/2202.05262), [Sleeper Agents](https://arxiv.org/abs/2401.05566), [Weak to strong](https://arxiv.org/abs/2312.09390), [Conformal](https://arxiv.org/abs/2107.07511), [Ensembles](https://arxiv.org/abs/1612.01474) |
| Worlds and robots | [World Models](https://arxiv.org/abs/1803.10122), [MuZero](https://arxiv.org/abs/1911.08265), [DreamerV3](https://arxiv.org/abs/2301.04104), [I-JEPA](https://arxiv.org/abs/2301.08243), [Diffusion Policy](https://arxiv.org/abs/2303.04137), [ACT](https://arxiv.org/abs/2304.13705), [RT-2](https://arxiv.org/abs/2307.15818), [OpenVLA](https://arxiv.org/abs/2406.09246), [π0](https://arxiv.org/abs/2410.24164) |
| 3D, science, privacy | [NeRF](https://arxiv.org/abs/2003.08934), [Gaussian splatting](https://arxiv.org/abs/2308.04079), [LLaVA](https://arxiv.org/abs/2304.08485), [PINNs](https://arxiv.org/abs/1711.10561), [FedAvg](https://arxiv.org/abs/1602.05629), [DP-SGD](https://arxiv.org/abs/1607.00133) |

## Web pages, read as search summaries

- Hardware figures: [InferenceX chip table](https://inferencex.semianalysis.com/gpu-specs), [Civo](https://www.civo.com/blog/comparing-nvidia-b200-and-h100), [Vast.ai](https://vast.ai/blog/nvidia-h200-vs-b200-comparing-datacenter-grade-accelerators)
- Hybrid designs: [Sebastian Raschka](https://sebastianraschka.com/blog/2026/full-to-hybrid-attention.html)
- Robots: [NVIDIA's review of ICLR 2027 papers](https://research.nvidia.com/labs/srl/projects/vla-iclr-2027/), [robustness review, a preprint](https://www.preprints.org/manuscript/202606.1149/v1)
- EU dates: [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement)
- Interviews: [Lightning AI guide](https://dataford.io/interview-guides/lightning-ai/research-engineer), [IFM guide](https://dataford.io/interview-guides/institute-of-foundation-models/machine-learning-engineer)
- FSDP code: [PyTorch tutorial](https://github.com/pytorch/tutorials/blob/main/intermediate_source/FSDP_tutorial.rst)

Some statements come from general knowledge and were not looked up: the Llama 3 token count, AlphaFold and weather models, chain-of-thought faithfulness, and the review of fluid-equation papers. Check those before quoting them.

## Limits

- All experiments are toys on a CPU. They show mechanisms.
- The reward-hacking and lane-keeping results are simulations, designed to show an effect.
- No multi-GPU code was run.
- No medical, legal or safety claim here is advice.
