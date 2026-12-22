#!/bin/bash
#SBATCH --job-name=tifs_ablation
#SBATCH --partition=l40s
#SBATCH --gres=gpu:l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --output=run_%j.out
#SBATCH --error=run_%j.err

source ~/venv_df/bin/activate
cd ~/deepfake/tifs_ablation
python3 -u bench_ablation.py
