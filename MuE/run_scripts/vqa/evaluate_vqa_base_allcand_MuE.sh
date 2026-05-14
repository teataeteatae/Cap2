#!/usr/bin/env bash

set -euo pipefail

# Single-node MuE VQA all-candidate evaluation script for OFA-Base.
#
# Usage:
#   cd run_scripts/vqa
#   CUDA_VISIBLE_DEVICES=0,1,2,3 bash evaluate_vqa_base_allcand_MuE.sh val /path/to/checkpoint_best.pt
#
# The checkpoint should come from `train_vqa_base_MuE.sh` or another run that
# was trained with `--train_mue`.

if [ "$#" -lt 2 ]; then
    echo "Usage: bash evaluate_vqa_base_allcand_MuE.sh <val|test> <checkpoint_path>"
    exit 1
fi

export MASTER_PORT="${MASTER_PORT:-8083}"

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
project_root="$(cd "${script_dir}/../.." && pwd)"
export PYTHONPATH="${project_root}:${project_root}/fairseq:${PYTHONPATH:-}"
python_bin="${PYTHON_BIN:-python}"

user_dir=../../ofa_module
bpe_dir=../../utils/BPE

split="$1"
path="$2"

data=../../dataset/vqa_data/vqa_"${split}".tsv
ans2label_file=../../dataset/vqa_data/trainval_ans2label.pkl
result_path="${RESULT_PATH:-../../results/vqa_${split}_base_allcand_mue}"
selected_cols=0,5,2,3,4
nproc_per_node="${NPROC_PER_NODE:-4}"

img_thres="${IMG_THRES:-0.99}"
txt_thres="${TXT_THRES:-0.99}"
decoder_thres="${DECODER_THRES:-0.90}"

for required_file in "${path}" "${data}" "${ans2label_file}"; do
    if [ ! -f "${required_file}" ]; then
        echo "Missing required file: ${required_file}"
        exit 1
    fi
done

"${python_bin}" -m torch.distributed.launch --nproc_per_node="${nproc_per_node}" --master_port="${MASTER_PORT}" ../../evaluate.py \
    "${data}" \
    --path="${path}" \
    --user-dir="${user_dir}" \
    --task=vqa_gen \
    --batch-size=8 \
    --log-format=simple --log-interval=10 \
    --seed=7 \
    --gen-subset="${split}" \
    --results-path="${result_path}" \
    --fp16 \
    --ema-eval \
    --num-workers=0 \
    --img_thres="${img_thres}" \
    --txt_thres="${txt_thres}" \
    --decoder_thres="${decoder_thres}" \
    --model-overrides="{\"data\":\"${data}\",\"bpe_dir\":\"${bpe_dir}\",\"selected_cols\":\"${selected_cols}\",\"ans2label_file\":\"${ans2label_file}\"}"

echo "MuE VQA evaluation finished."
echo "Results: ${result_path}"
