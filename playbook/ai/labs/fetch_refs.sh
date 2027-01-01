#!/bin/sh
# Downloads the freely available papers and text the labs use. Usage: sh fetch_refs.sh refs
mkdir -p "$1" && cd "$1" || exit 1
A=https://arxiv.org/pdf
while read -r name id; do curl -sL -o "$name.pdf" "$A/$id" && pdftotext -layout "$name.pdf" "$name.txt"; done <<L
attention 1706.03762v7
lora 2106.09685v2
chinchilla 2203.15556v1
rag 2005.11401v4
dpo 2305.18290v3
vllm 2309.06180v1
rope 2104.09864v5
gqa 2305.13245v3
ddpm 2006.11239v2
react 2210.03629v3
judge 2306.05685v4
specdec 2211.17192v2
lostmiddle 2307.03172v3
hnsw 1603.09320v4
qlora 2305.14314v1
r1 2501.12948v1
flash 2205.14135v2
L
curl -sL -o shakes.txt https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt
