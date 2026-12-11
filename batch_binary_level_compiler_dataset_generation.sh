python3 batch_binary_level_compiler_dataset_generation.py \
  --dataset_path /tmp/split_dataset/train \
  --output_path /path/to/dataset/normalized_instruction/binaries_train.pkl;
python3 batch_binary_level_compiler_dataset_generation.py \
  --dataset_path /tmp/split_dataset/validation \
  --output_path /path/to/dataset/normalized_instruction/binaries_validation.pkl;
python3 batch_binary_level_compiler_dataset_generation.py \
  --dataset_path /tmp/split_dataset/test \
  --output_path /path/to/dataset/normalized_instruction/binaries_test.pkl;
