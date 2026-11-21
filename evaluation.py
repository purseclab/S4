import joblib
import copy
from sklearn.metrics import classification_report
from train import tokenizer, vectorization
from config import TESTING_PKL_PATH, MODEL_BUNDLE_PATH, MAX_INST_SEQ_LENGTH

from tqdm import tqdm


def main():
    print(f'Loading model bundle from {MODEL_BUNDLE_PATH}...')
    model_bundle = joblib.load(MODEL_BUNDLE_PATH)
    
    sorted_compilers = model_bundle['compilers']
    incremental_trained_classifiers = model_bundle['classifiers']
    incremental_trained_vectorizers = model_bundle['vectorizers']

    print(f'Loading test data from {TESTING_PKL_PATH}...')
    test_data: dict = joblib.load(TESTING_PKL_PATH)

    # evaluation
    # key: compiler name, value: the prediction of all test samples [0,0,0,1,0,1,0,0,...]
    all_preds = {}

    print('Starting evaluation...')
    # get the results from all incremental training classifiers
    for c in tqdm(sorted_compilers):
        # the test data for the j-th incremental trained classifier
        # use the specific vectorizer for this classifier
        X_test, y_test, _ = vectorization(test_data, vectorizer=incremental_trained_vectorizers[c],
                                          max_inst_seq_length=MAX_INST_SEQ_LENGTH,
                                          involved_compilers=sorted_compilers)

        all_preds[c] = incremental_trained_classifiers[c].predict(X_test)

    print('Getting final decision...')
    # get the final decision
    final_preds = []
    for j in range(len(X_test)):

        # the prediction for the j-th test sample
        found = False
        for c in reversed(sorted_compilers):
            if all_preds[c][j] == 1:
                final_preds.append(sorted_compilers.index(c))
                found = True
                break
        
        if not found:
            # Rejection: mark as -1 if no classifier predicts positive
            final_preds.append(-1)

    labels = list(range(len(sorted_compilers)))
    target_names = copy.deepcopy(sorted_compilers)

    if -1 in final_preds:
        labels.append(-1)
        target_names.append('Rejected')

    print(classification_report(y_test, final_preds, labels=labels, target_names=target_names, digits=4, zero_division=0))


if __name__ == '__main__':
    main()
