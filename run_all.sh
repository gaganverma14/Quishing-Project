#!/bin/bash
# Rebuild everything from scratch: data for 5 seeds, experiments, aggregation, guide.
set -e
cd "$(dirname "$0")"
rm -f outputs/results/raw_seed*.csv
for s in 0 1 2 3 4; do
  (cd data_generation && python build_dataset.py --seed $s --n 300 > /dev/null)
  (cd models && python run_experiments.py --seed $s)
done
(cd data_generation && python export_qr_images.py --seed 0)
(cd models && python aggregate.py > /dev/null)
python docs/make_guide.py
