import copy
import joblib
import numpy as np

from xgboost import XGBClassifier
from sklearn.feature_extraction.text import CountVectorizer

from config import (
    SORTED_COMPILERS,
    TRAINING_PKL_PATH,
    MODEL_BUNDLE_PATH,
    MAX_INST_SEQ_LENGTH,
    VECTORIZER_PARAMS,
    XGB_PARAMS,
)

# Separate function for joblib/pickle serialization compatibility
def tokenizer(x):
    return x.split(' ')


def vectorization(data: dict[str, dict[str, list[tuple]]], vectorizer=None, max_inst_seq_length=MAX_INST_SEQ_LENGTH,
                  involved_compilers=None):
    corpus = []
    y = []

    for i, compiler in enumerate(involved_compilers):

        for inst_seqs in data[compiler].values():
            for inst_tuple in inst_seqs:
                inst_tuple = inst_tuple[:min(max_inst_seq_length, len(inst_tuple) - 1)]

                # opcode_list = [inst.split(',', maxsplit=1)[0] for inst in inst_tuple]
                # corpus.append(' '.join(opcode_list))
                corpus.append(' '.join(inst_tuple))
                y.append(i)

    if vectorizer is None:
        vectorizer = CountVectorizer(tokenizer=tokenizer, **VECTORIZER_PARAMS)
        vectorizer.fit(corpus)

    X = vectorizer.transform(corpus).toarray()
    y = np.array(y)

    return X, y, vectorizer


def binary_vectorization(data: dict[str, dict[str, list[tuple]]], vectorizer=None, max_inst_seq_length=MAX_INST_SEQ_LENGTH,
                         negative_compilers: list = None, positive_compilers: list = None):
    corpus = []
    y = []

    for compiler in negative_compilers + positive_compilers:

        for inst_seqs in data[compiler].values():
            for inst_tuple in inst_seqs:
                inst_tuple = inst_tuple[:min(max_inst_seq_length, len(inst_tuple) - 1)]

                # opcode_list = [inst.split(',', maxsplit=1)[0] for inst in inst_tuple]
                # corpus.append(' '.join(opcode_list))
                corpus.append(' '.join(inst_tuple))

                if compiler in negative_compilers:
                    y.append(0)
                else:
                    y.append(1)

    if vectorizer is None:
        vectorizer = CountVectorizer(tokenizer=tokenizer, **VECTORIZER_PARAMS)
        vectorizer.fit(corpus)

    X = vectorizer.transform(corpus).toarray()
    y = np.array(y)

    return X, y, vectorizer


def main():
    train_data: dict = joblib.load(TRAINING_PKL_PATH)

    for compiler in SORTED_COMPILERS:
        assert compiler in train_data.keys()

    # now start incremental experiments

    incremental_trained_classifiers = {}
    incremental_trained_vectorizers = {}

    # the compilers are trained in the incremental binary mode
    for j in range(len(SORTED_COMPILERS)):
        cnt_classifier = SORTED_COMPILERS[j]
        print(f'Classifier for {cnt_classifier} is trained in the incremental training mode')
        if cnt_classifier not in incremental_trained_classifiers.keys():
            if j == 0:
                # SPECIAL CASE for the first compiler: use the second one as negative samples
                X_train, y_train, vectorizer = binary_vectorization(train_data, max_inst_seq_length=MAX_INST_SEQ_LENGTH,
                                                                    negative_compilers=[SORTED_COMPILERS[1]],
                                                                    positive_compilers=[cnt_classifier])
            else:
                # construct the training data: current compiler vs all previous compilers
                X_train, y_train, vectorizer = binary_vectorization(train_data, max_inst_seq_length=MAX_INST_SEQ_LENGTH,
                                                                    negative_compilers=SORTED_COMPILERS[:j],
                                                                    positive_compilers=[cnt_classifier])
            model = XGBClassifier(**XGB_PARAMS)
            model.fit(X_train, y_train)

            incremental_trained_classifiers[cnt_classifier] = copy.deepcopy(model)
            incremental_trained_vectorizers[cnt_classifier] = copy.deepcopy(vectorizer)

    # serialize the incremental trained classifiers, vectorizers, and metadata
    model_bundle = {
        'compilers': SORTED_COMPILERS,
        'classifiers': incremental_trained_classifiers,
        'vectorizers': incremental_trained_vectorizers
    }
    joblib.dump(model_bundle, MODEL_BUNDLE_PATH)
    print(f'Models bundled and saved to {MODEL_BUNDLE_PATH}')


if __name__ == '__main__':
    main()
