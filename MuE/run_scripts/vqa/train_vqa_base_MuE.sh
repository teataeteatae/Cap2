#!/usr/bin/env bash

set -euo pipefail

# Single-node MuE VQA finetuning script for OFA-Base.
#
# Required assets:
# - ../../checkpoints/ofa_base.pt
# - ../../dataset/vqa_data/vqa_train.tsv
# - ../../dataset/vqa_data/vqa_val.tsv
# - ../../dataset/vqa_data/trainval_ans2label.pkl
#
# Example:
#   cd run_scripts/vqa
#   CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 NPROC_PER_NODE=8 bash train_vqa_base_MuE.sh
#
# To warm-start from an existing VQA checkpoint instead of the base pretrain:
#   RESTORE_FILE=../../checkpoints/vqa_base_best.pt bash train_vqa_base_MuE.sh

export MASTER_PORT="${MASTER_PORT:-8315}"

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
project_root="$(cd "${script_dir}/../.." && pwd)"
export PYTHONPATH="${project_root}:${project_root}/fairseq:${PYTHONPATH:-}"
default_python_bin=/home/Tenemin/miniconda3/envs/ofa/bin/python
if [ -n "${PYTHON_BIN:-}" ]; then
    python_bin="${PYTHON_BIN}"
elif [ -x "${default_python_bin}" ]; then
    python_bin="${default_python_bin}"
else
    python_bin=python
fi

if [ -n "${CUDA_VISIBLE_DEVICES:-}" ]; then
    visible_gpu_count="$(awk -F',' '{print NF}' <<< "${CUDA_VISIBLE_DEVICES}")"
else
    visible_gpu_count=8
fi

log_dir="${LOG_DIR:-./vqa_mue_logs}"
save_dir="${SAVE_DIR:-./vqa_mue_checkpoints}"
mkdir -p "${log_dir}" "${save_dir}"

bpe_dir=../../utils/BPE
user_dir=../../ofa_module

data_dir=../../dataset/vqa_data
data="${DATA:-${data_dir}/vqa_train.tsv,${data_dir}/vqa_val.tsv}"
ans2label_file="${ANS2LABEL_FILE:-../../dataset/vqa_data/trainval_ans2label.pkl}"
selected_cols="${SELECTED_COLS:-0,5,2,3,4}"

task=vqa_gen
arch=ofa_base
criterion=MuE_Task_Loss
label_smoothing=0.1
batch_size="${BATCH_SIZE:-4}"
update_freq="${UPDATE_FREQ:-4}"
resnet_drop_path_rate=0.0
encoder_drop_path_rate=0.1
decoder_drop_path_rate=0.1
dropout=0.1
attention_dropout=0.0
max_src_length=80
max_object_length=30
max_tgt_length=30
num_bins=1000
patch_image_size=480
max_epoch="${MAX_EPOCH:-15}"
warmup_ratio="${WARMUP_RATIO:-0.04}"
lr="${LR:-5e-5}"
valid_batch_size="${VALID_BATCH_SIZE:-20}"
nproc_per_node="${NPROC_PER_NODE:-${visible_gpu_count}}"
keep_last_epochs="${KEEP_LAST_EPOCHS:-15}"
save_interval_updates="${SAVE_INTERVAL_UPDATES:-}"
validate_interval_updates="${VALIDATE_INTERVAL_UPDATES:-}"

uses_ema="--uses-ema"
store_ema="--store-ema"
ema_fp32="--ema-fp32"
ema_decay=0.9999
ema_start_update=0
val_inference_type=allcand

run_name="${RUN_NAME:-base_mue_ep${max_epoch}_lr${lr}_warm${warmup_ratio}}"
log_file="${log_dir}/${run_name}.log"
save_path="${save_dir}/${run_name}"
mkdir -p "${save_path}"

resume_mode="${RESUME:-0}"
restore_file="${RESTORE_FILE:-}"
reset_args=(--reset-optimizer --reset-dataloader --reset-meters)

if [ "${resume_mode}" = "1" ]; then
    if [ -z "${restore_file}" ]; then
        restore_file="${save_path}/checkpoint_last.pt"
    fi
    reset_args=()
else
    if [ -z "${restore_file}" ]; then
        restore_file=../../checkpoints/ofa_base.pt
        if [ ! -f "${restore_file}" ] && [ -f ../../checkpoints/vqa_base_best.pt ]; then
            restore_file=../../checkpoints/vqa_base_best.pt
        fi
    fi
fi

if [ ! -f "${restore_file}" ]; then
    echo "Missing restore checkpoint: ${restore_file}"
    echo "Place ofa_base.pt or set RESTORE_FILE=/path/to/checkpoint.pt"
    exit 1
fi

echo "Using python: ${python_bin}"
echo "Resume mode: ${resume_mode}"
echo "Restore file: ${restore_file}"
echo "Save dir: ${save_path}"

IFS=',' read -r train_path valid_path <<< "${data}"
for required_file in "${train_path}" "${valid_path}" "${ans2label_file}"; do
    if [ ! -f "${required_file}" ]; then
        echo "Missing required dataset file: ${required_file}"
        echo "Expected VQA data under ${data_dir}"
        exit 1
    fi
done

extra_interval_args=()
if [ -n "${save_interval_updates}" ]; then
    extra_interval_args+=("--save-interval-updates=${save_interval_updates}")
fi
if [ -n "${validate_interval_updates}" ]; then
    extra_interval_args+=("--validate-interval-updates=${validate_interval_updates}")
fi

"${python_bin}" -m torch.distributed.launch --nproc_per_node="${nproc_per_node}" --master_port="${MASTER_PORT}" ../../train.py \
    "${data}" \
    --selected-cols="${selected_cols}" \
    --bpe-dir="${bpe_dir}" \
    --user-dir="${user_dir}" \
    --restore-file="${restore_file}" \
    "${reset_args[@]}" \
    --save-dir="${save_path}" \
    --task="${task}" \
    --arch="${arch}" \
    --criterion="${criterion}" \
    --label-smoothing="${label_smoothing}" \
    --batch-size="${batch_size}" \
    --update-freq="${update_freq}" \
    --encoder-normalize-before \
    --decoder-normalize-before \
    --share-decoder-input-output-embed \
    --share-all-embeddings \
    --layernorm-embedding \
    --patch-layernorm-embedding \
    --code-layernorm-embedding \
    --resnet-drop-path-rate="${resnet_drop_path_rate}" \
    --encoder-drop-path-rate="${encoder_drop_path_rate}" \
    --decoder-drop-path-rate="${decoder_drop_path_rate}" \
    --dropout="${dropout}" \
    --attention-dropout="${attention_dropout}" \
    --weight-decay=0.01 \
    --optimizer=adam \
    --adam-betas="(0.9,0.999)" \
    --adam-eps=1e-08 \
    --clip-norm=1.0 \
    --lr-scheduler=polynomial_decay \
    --lr="${lr}" \
    --max-epoch="${max_epoch}" \
    --warmup-ratio="${warmup_ratio}" \
    --log-format=simple \
    --log-interval=10 \
    --fixed-validation-seed=7 \
    --keep-last-epochs="${keep_last_epochs}" \
    --save-interval=1 --validate-interval=1 \
    --best-checkpoint-metric=vqa_score --maximize-best-checkpoint-metric \
    --max-src-length="${max_src_length}" \
    --max-object-length="${max_object_length}" \
    --max-tgt-length="${max_tgt_length}" \
    --find-unused-parameters \
    --freeze-encoder-embedding \
    --freeze-decoder-embedding \
    --ans2label-file="${ans2label_file}" \
    --valid-batch-size="${valid_batch_size}" \
    --add-type-embedding \
    --scale-attn \
    --scale-fc \
    --scale-heads \
    --disable-entangle \
    --num-bins="${num_bins}" \
    --patch-image-size="${patch_image_size}" \
    --prompt-type=prev_output \
    --fp16 \
    --fp16-scale-window=512 \
    --add-object \
    ${uses_ema} \
    ${store_ema} \
    ${ema_fp32} \
    --ema-decay="${ema_decay}" \
    --ema-start-update="${ema_start_update}" \
    --val-inference-type="${val_inference_type}" \
    --train_mue \
    --num-workers=0 \
    "${extra_interval_args[@]}" > "${log_file}" 2>&1

echo "MuE VQA finetuning finished."
echo "Log: ${log_file}"
echo "Checkpoint dir: ${save_path}"
