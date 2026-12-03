#!/usr/bin/env python3
"""Step-by-step, explainable Multinomial Naive Bayes email classification.

Input CSV files (default names):
  training_emails1.csv: email_text,label (SPAM or NOT_SPAM)
  testing_emails1.csv: email_text,label (label optional)
  keywords.csv: keyword

Every mathematical step is printed and saved. Only standard Python is required.
"""
import argparse
import csv
import re
from collections import Counter
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 100
CLASSES = ('NOT_SPAM', 'SPAM')
TOKEN_PATTERN = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)?", re.I)


def words(text):
    """Convert complete email sentences into lowercase whole-word tokens."""
    return TOKEN_PATTERN.findall(str(text).lower())


def read_table(filename):
    with open(filename, encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f'{filename}: CSV header is missing')
        return list(reader), reader.fieldnames


def column(headers, choices, required=True):
    lookup = {h.strip().lower(): h for h in headers}
    for name in choices:
        if name in lookup:
            return lookup[name]
    if required:
        raise ValueError(f'Expected one of {choices}; available columns: {headers}')
    return None


def label(value):
    value = str(value).strip().upper().replace(' ', '_').replace('-', '_')
    aliases = {'SPAM': 'SPAM', '1': 'SPAM', 'NOT_SPAM': 'NOT_SPAM',
               'HAM': 'NOT_SPAM', 'LEGITIMATE': 'NOT_SPAM', '0': 'NOT_SPAM'}
    if value not in aliases:
        raise ValueError(f'Unknown label: {value!r}')
    return aliases[value]


def save_csv(filename, rows, fields):
    with open(filename, 'w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--train', default='training_emails1.csv')
    parser.add_argument('--test', default='testing_emails1.csv')
    parser.add_argument('--keywords', default='keywords.csv')
    parser.add_argument('--auto-keywords', action='store_true', help='Discover words from training emails only')
    parser.add_argument('--output', default='results_step_by_step')
    parser.add_argument('--all', action='store_true', help='Display calculations for all testing emails')
    parser.add_argument('--limit', type=int, default=3, help='Test emails to display by default')
    args = parser.parse_args()
    if args.limit < 0:
        parser.error('--limit cannot be negative')

    training, training_headers = read_table(args.train)
    testing, testing_headers = read_table(args.test)
    if not training:
        raise ValueError('Training CSV is empty')
    train_text = column(training_headers, ('email_text', 'text', 'message', 'body', 'email', 'content'))
    train_label = column(training_headers, ('label', 'class', 'category', 'type'))
    test_text = column(testing_headers, ('email_text', 'text', 'message', 'body', 'email', 'content'))
    test_label = column(testing_headers, ('label', 'class', 'category', 'type'), required=False)

    labels = [label(row[train_label]) for row in training]
    email_counts = Counter(labels)
    if any(email_counts[c] == 0 for c in CLASSES):
        raise ValueError('Training CSV must contain both SPAM and NOT_SPAM emails')

    if args.auto_keywords:
        vocabulary = sorted({w for row in training for w in words(row[train_text])})
    else:
        keyword_rows, keyword_headers = read_table(args.keywords)
        key = column(keyword_headers, ('keyword', 'word', 'term'))
        vocabulary = []
        for row in keyword_rows:
            tokens = words(row[key])
            if len(tokens) != 1:
                raise ValueError('Every keyword entry must contain one word')
            if tokens[0] not in vocabulary:
                vocabulary.append(tokens[0])
    if not vocabulary:
        raise ValueError('No keywords were found')
    vocabulary_set = set(vocabulary)
    size = len(vocabulary)

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    report = []

    def show(message='', console=True):
        line = str(message)
        report.append(line)
        if console:
            print(line)

    def heading(number, title):
        show('\n' + '=' * 76)
        show(f'STEP {number}: {title}')
        show('=' * 76)

    heading(1, 'PROBLEM DEFINITION')
    show('Goal: classify an unseen email as SPAM or NOT_SPAM.')
    show(f'Number of training emails = {len(training)}')
    show(f'Number of testing emails  = {len(testing)}')
    show('Method: Multinomial Naive Bayes using word frequencies.')

    heading(2, 'FEATURE SELECTION AND EXTRACTION')
    show('Selected vocabulary V = {' + ', '.join(vocabulary) + '}')
    show(f'Vocabulary size |V| = {size}')
    show('Tokenization: lowercase text and count complete words, not substrings.')
    show('Other words in each realistic email are ignored when keywords.csv is used.')

    heading(3, 'TRAINING STATISTICS AND PRIOR PROBABILITIES')
    frequency = {c: Counter() for c in CLASSES}
    for row, c in zip(training, labels):
        frequency[c].update(w for w in words(row[train_text]) if w in vocabulary_set)
    total_words = {c: sum(frequency[c].values()) for c in CLASSES}
    priors = {c: Decimal(email_counts[c]) / Decimal(len(training)) for c in CLASSES}
    for c in CLASSES:
        show(f'\nClass: {c}')
        show(f'Number of emails = {email_counts[c]}')
        for w in vocabulary:
            show(f'  count({w}, {c}) = {frequency[c][w]}')
        show(f'Total selected keyword occurrences = {total_words[c]}')
        show(f'P({c}) = number of {c} emails / total training emails')
        show(f'       = {email_counts[c]} / {len(training)} = {priors[c]:.8f}')
    show('\nNOTE: Class priors use EMAIL COUNTS, not keyword counts.')

    heading(4, 'TRAINING: LAPLACE SMOOTHING AND LIKELIHOODS')
    show('Formula: P(word | class) = (count(word, class) + 1) / (total selected words in class + |V|)')
    likelihood = {}
    probability_rows = []
    for c in CLASSES:
        denominator = total_words[c] + size
        show(f'\nClass {c}: denominator = {total_words[c]} + {size} = {denominator}')
        likelihood[c] = {}
        for w in vocabulary:
            numerator = frequency[c][w] + 1
            p = Decimal(numerator) / Decimal(denominator)
            likelihood[c][w] = p
            show(f'P({w} | {c}) = ({frequency[c][w]} + 1) / ({total_words[c]} + {size})'
                 f' = {numerator}/{denominator} = {p:.8f}')
        show(f'Check: sum of likelihoods = {sum(likelihood[c].values()):.8f}')
    for w in vocabulary:
        probability_rows.append({'keyword': w,
            'count_NOT_SPAM': frequency['NOT_SPAM'][w], 'count_SPAM': frequency['SPAM'][w],
            'P_word_given_NOT_SPAM': str(likelihood['NOT_SPAM'][w]),
            'P_word_given_SPAM': str(likelihood['SPAM'][w])})
    save_csv(output / 'learned_probabilities.csv', probability_rows, list(probability_rows[0]))

    heading(5, 'THE TRAINED MODEL')
    show('The model consists of the two prior probabilities and the likelihood table above.')
    show('No test labels or test keyword frequencies are used to train the model.')

    heading(6, 'TESTING: SHOW EVERY MULTIPLICATION')
    results = []
    truths = []
    predictions = []
    for i, row in enumerate(testing, 1):
        visible = args.all or i <= args.limit
        message = row[test_text]
        observed = Counter(w for w in words(message) if w in vocabulary_set)
        email_id = row.get('email_id') or str(i)
        show(f'\nTEST EMAIL {i} (ID: {email_id})', visible)
        show(f'Complete email: {message}', visible)
        show('Extracted feature vector: ' + ', '.join(f'{w}={observed[w]}' for w in vocabulary), visible)
        scores = {}
        for c in CLASSES:
            score = priors[c]
            show(f'\nCalculate Score({c})', visible)
            show(f'Score({c}) = P({c}) × PRODUCT[P(word | {c}) ^ frequency(word)]', visible)
            show(f'Start with prior P({c}) = {priors[c]:.10f}', visible)
            factors = [f'{priors[c]:.8f}']
            for w in vocabulary:
                if observed[w] == 0:
                    show(f'  {w}: frequency 0, so factor = 1 (no effect)', visible)
                    continue
                factor = likelihood[c][w] ** observed[w]
                factors.append(f'({likelihood[c][w]:.8f})^{observed[w]}')
                show(f'  {w}: P({w}|{c})^{observed[w]} = '
                     f'({likelihood[c][w]:.8f})^{observed[w]} = {factor:.12f}', visible)
                score *= factor
                show(f'  Running multiplication = {score:.14f}', visible)
            scores[c] = score
            show('Full substitution: ' + ' × '.join(factors), visible)
            show(f'FINAL Score({c}) = {score:.12f}', visible)

        heading_text = 'STEP 7: DECISION RULE AND EXPLAINABLE AI'
        show('\n' + heading_text, visible)
        normalizer = sum(scores.values())
        posterior = {c: scores[c] / normalizer for c in CLASSES}
        predicted = max(CLASSES, key=lambda c: scores[c])
        show(f'Compare Score(NOT_SPAM)={scores["NOT_SPAM"]:.12f} '
             f'and Score(SPAM)={scores["SPAM"]:.12f}', visible)
        show('Posterior = class score / (NOT_SPAM score + SPAM score)', visible)
        for c in CLASSES:
            show(f'P({c} | email) = {scores[c]:.12f} / {normalizer:.12f} '
                 f'= {posterior[c]:.6%}', visible)
        show(f'FINAL PREDICTION = {predicted}', visible)
        show('Keyword explanations (individual likelihood comparison):', visible)
        for w in vocabulary:
            if observed[w]:
                a = likelihood['NOT_SPAM'][w]
                b = likelihood['SPAM'][w]
                favors = 'SPAM' if b > a else 'NOT_SPAM' if a > b else 'NEITHER'
                show(f'  {w} appears {observed[w]} time(s); '
                     f'P({w}|NOT_SPAM)={a:.6f}, P({w}|SPAM)={b:.6f}; favors {favors}', visible)
        if not sum(observed.values()):
            show('No selected keywords found: the prediction follows the class priors.', visible)
        actual = ''
        if test_label and str(row[test_label]).strip():
            actual = label(row[test_label])
            truths.append(actual)
            predictions.append(predicted)
            show(f'Actual label = {actual}; correct = {actual == predicted}', visible)
        record = {'record_number': i, 'email_id': email_id, 'email_text': message, 'actual_label': actual,
                  'predicted_label': predicted,
                  'score_NOT_SPAM': str(scores['NOT_SPAM']), 'score_SPAM': str(scores['SPAM']),
                  'P_NOT_SPAM': str(posterior['NOT_SPAM']), 'P_SPAM': str(posterior['SPAM'])}
        record.update({f'count_{w}': observed[w] for w in vocabulary})
        results.append(record)

    if results:
        save_csv(output / 'predictions.csv', results, list(results[0]))
        heading(7, 'SUMMARY OF ALL TEST EMAIL PREDICTIONS')
        show(f'{"ID":<10} {"ACTUAL":<12} {"PREDICTED":<12} {"P(SPAM)":>12} {"RESULT":<10}')
        for record in results:
            actual = record['actual_label'] or 'UNKNOWN'
            outcome = 'CORRECT' if actual == record['predicted_label'] else ('WRONG' if actual != 'UNKNOWN' else 'N/A')
            show(f"{record['email_id']:<10} {actual:<12} {record['predicted_label']:<12} {float(record['P_SPAM']):>12.4%} {outcome:<10}")

    heading(8, 'CONFUSION MATRIX AND EVALUATION')
    if truths:
        tp = sum(a == 'SPAM' and p == 'SPAM' for a, p in zip(truths, predictions))
        tn = sum(a == 'NOT_SPAM' and p == 'NOT_SPAM' for a, p in zip(truths, predictions))
        fp = sum(a == 'NOT_SPAM' and p == 'SPAM' for a, p in zip(truths, predictions))
        fn = sum(a == 'SPAM' and p == 'NOT_SPAM' for a, p in zip(truths, predictions))
        n = len(truths)
        accuracy = (tp + tn) / n
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        show('Confusion matrix: rows = actual class; columns = predicted class')
        show('                    NOT_SPAM   SPAM')
        show(f'Actual NOT_SPAM       {tn:6d} {fp:6d}')
        show(f'Actual SPAM           {fn:6d} {tp:6d}')
        show(f'TP={tp}, TN={tn}, FP={fp}, FN={fn}')
        show(f'Accuracy  = (TP+TN)/N = ({tp}+{tn})/{n} = {accuracy:.4%}')
        show(f'Precision = TP/(TP+FP) = {tp}/({tp}+{fp}) = {precision:.4%}')
        show(f'Recall    = TP/(TP+FN) = {tp}/({tp}+{fn}) = {recall:.4%}')
        show(f'F1-score  = 2*Precision*Recall/(Precision+Recall) = {f1:.4%}')
        save_csv(output / 'confusion_matrix.csv', [
            {'actual': 'NOT_SPAM', 'predicted_NOT_SPAM': tn, 'predicted_SPAM': fp},
            {'actual': 'SPAM', 'predicted_NOT_SPAM': fn, 'predicted_SPAM': tp}],
            ['actual', 'predicted_NOT_SPAM', 'predicted_SPAM'])
        save_csv(output / 'metrics.csv', [{
            'labeled_test_emails': n, 'TP': tp, 'TN': tn, 'FP': fp, 'FN': fn,
            'accuracy': accuracy, 'precision': precision, 'recall': recall, 'f1_score': f1}],
            ['labeled_test_emails', 'TP', 'TN', 'FP', 'FN',
             'accuracy', 'precision', 'recall', 'f1_score'])
        if len(set(truths)) < 2:
            show('CAUTION: The labeled test set contains only one class; performance metrics are limited.')
    else:
        show('No labeled testing emails: metrics cannot be calculated.')
    (output / 'full_step_by_step_explanation.txt').write_text('\n'.join(report) + '\n', encoding='utf-8')
    show(f'\nSaved CSV results and full explanations in: {output.resolve()}')


if __name__ == '__main__':
    main()
