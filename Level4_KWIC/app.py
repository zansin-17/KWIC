from flask import Flask, render_template, request
from Level3_pos import kwic

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    results = []
    max_context_length = 30
    pos_map = {}
    color = "#FF0000"
    if request.method == 'POST':
        # banana.txtを読み込む
        with open('banana.txt', encoding='utf-8') as f:
            text = f.read()
        target = request.form['target']
        search_type = request.form['search_type']
        sort_mode = request.form['sort_mode']
        window = int(request.form['window'])
        color = request.form['color']
        results, max_context_length, pos_map = kwic(text, target, search_type, window, color, sort_mode)
        return render_template('index.html', results=results, max_context_length=max_context_length, pos_map=pos_map, color=color)
    
    return render_template('index.html', results=results, max_context_length=max_context_length, pos_map=pos_map, color=color)

if __name__ == '__main__':
    app.run(debug=True)