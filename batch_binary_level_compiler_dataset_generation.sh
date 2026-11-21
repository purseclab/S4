python3 -m compiler.batch_binary_level_compiler_dataset_generation \
  --dataset_path /tmp/split_dataset/train \
  --output_path /path/to/dataset/compiler/normalized_instruction/binaries_train.pkl;
python3 -m compiler.batch_binary_level_compiler_dataset_generation \
  --dataset_path /tmp/split_dataset/test \
  --output_path /path/to/dataset/compiler/normalized_instruction/binaries_test.pkl;
