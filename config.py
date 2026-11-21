# Dataset and model bundle paths
TRAINING_PKL_PATH = '/dev/shm/binaries_train.pkl'
TESTING_PKL_PATH = '/dev/shm/binaries_test.pkl'
MODEL_BUNDLE_PATH = 'models_bundle.pkl'

# Compilers sorted by their release date
SORTED_COMPILERS = [
    'gcc-4.9.4', 'clang-4.0', 'clang-5.0', 'gcc-5.5.0', 'gcc-7.3.0', 'clang-6.0',
    'gcc-8.2.0', 'clang-7.0', 'gcc-6.5.0', 'clang-8.0', 'clang-9.0', 'clang-10.0',
    'clang-11.0', 'gcc-10.3.0', 'clang-12.0', 'gcc-9.4.0', 'gcc-11.2.0', 'clang-13.0',
]

# Feature extraction hyperparameters
MAX_INST_SEQ_LENGTH = 32000
VECTORIZER_PARAMS = {
    'ngram_range': (1, 2),
    'token_pattern': None,
}

# Model hyperparameters (XGBClassifier)
XGB_PARAMS = {
    'nthread': 24,
}
