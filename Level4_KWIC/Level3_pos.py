from flask import Flask, render_template, request
import nltk
from nltk.tokenize import word_tokenize
from nltk import pos_tag, ne_chunk
from collections import Counter

nltk.download('punkt', quiet=True)
nltk.download('averaged_perceptron_tagger', quiet=True)
nltk.download('maxent_ne_chunker', quiet=True)
nltk.download('words', quiet=True)

app = Flask(__name__)

def kwic(text, target, search_type='token', window=5, color='red', sort_mode='sequential'):
    tokens = word_tokenize(text)
    tagged_tokens = pos_tag(tokens)
    entities = ne_chunk(tagged_tokens)
    results = []
    pos_map = {}
    max_context_length = 30

    for i, token in enumerate(tokens):
        matched = False
        if search_type == 'token' and token.lower() == target.lower():
            matched = True
        elif search_type == 'pos' and tagged_tokens[i][1] == target:
            matched = True
        elif search_type == 'entity':
            for subtree in entities:
                if isinstance(subtree, nltk.Tree) and subtree.label() == target:
                    for leaf in subtree.leaves():
                        if leaf[0].lower() == token.lower():
                            matched = True
                            break
        if matched:
            start = max(0, i - window)
            end = min(len(tokens), i + window + 1)
            left = ' '.join(tokens[start:i])
            keyword = tokens[i]
            right = ' '.join(tokens[i + 1:end])
            results.append((left, keyword, right))

    if results:
        max_left_length = max(len(left) for left, _, _ in results)
        max_context_length = max(30, max_left_length + 5)

        if sort_mode == 'token':
            right_words = [r[2].split()[0] for r in results if r[2].split()]
            freq = Counter(right_words)
            results.sort(
                key=lambda r: (
                    -freq.get(r[2].split()[0].lower(), 0) if r[2].split() else 0,
                    r[2].split()[0].lower() if r[2].split() else ''
                )
            )

        elif sort_mode == 'pos':
            right_tags = []
            pos_map = {}
            word_map = []

            for r in results:
                right_tokens = r[2].split()
                if right_tokens:
                    right_word = right_tokens[0]
                    tag = pos_tag([right_word])[0][1]
                    pos_map[(r[0], r[1], r[2])] = tag
                    right_tags.append(tag)
                    word_map.append(right_word.lower())

            pos_freq = Counter(right_tags)
            token_freq = Counter(word_map)

            results.sort(
                key=lambda r: (
                    -pos_freq.get(pos_map.get((r[0], r[1], r[2])), 0),
                    -token_freq.get(r[2].split()[0].lower(), 0) if r[2].split() else 0,
                    r[2].split()[0].lower() if r[2].split() else ''
                )
            )
        
        return results, max_context_length, pos_map
    else:
        return results, max_context_length, pos_map

@app.route('/', methods=['GET', 'POST'])
def index():
    results = []
    if request.method == 'POST':
        text = request.form['text']
        target = request.form['target']
        search_type = request.form['search_type']
        sort_mode = request.form['sort_mode']
        window = int(request.form['window'])
        results, max_context_length, pos_map = kwic(text, target, search_type, window, sort_mode)
        return render_template('index.html', results=results, max_context_length=max_context_length, pos_map=pos_map)

    return render_template('index.html', results=results)

if __name__ == '__main__':
    app.run(debug=True)