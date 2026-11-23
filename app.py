
import os
import re
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge
from compound_detector import find_compounds

app = Flask(__name__)
MAX_CHARS = 20000
# The limit applies to the entire HTTP request body, not just the text field.
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024
WORD_RE = re.compile(r"[^\W\d_]+(?:[’'-][^\W\d_]+)*", re.UNICODE)


def get_voikko():
    from libvoikko import Voikko
    dll_path = os.environ.get('VOIKKO_DLL_PATH', 'C:/Voikko')
    dictionary_path = os.environ.get('VOIKKO_DICTIONARY_PATH', 'C:/Voikko/dict')
    if os.name == 'nt':
        os.add_dll_directory(dll_path)
    Voikko.setLibrarySearchPath(dll_path)
    return Voikko('fi', dictionary_path)


def check_text(text, checker):
    issues = []
    for match in WORD_RE.finditer(text):
        word = match.group()
        if not checker.spell(word):
            issues.append({
                'type': 'spelling',
                'word': word,
                'start': match.start(),
                'end': match.end(),
                'suggestions': list(checker.suggest(word))[:5],
            })
    return issues


@app.errorhandler(RequestEntityTooLarge)
def request_too_large(_error):
    return jsonify(error='Pyyntö on liian suuri.'), 413


@app.get('/')
def index():
    return render_template('index.html')


@app.post('/api/check')
def check():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get('text'), str):
        return jsonify(error='Lähetä teksti JSON-muodossa.'), 400
    mode = data.get('mode', 'spelling')
    if mode not in ('spelling', 'compound'):
        return jsonify(error='Tuntematon tarkistustapa.'), 400
    text = data['text']
    if len(text) > MAX_CHARS:
        return jsonify(error=f'Teksti saa olla enintään {MAX_CHARS} merkkiä pitkä.'), 400
    if not text.strip():
        return jsonify(issues=[])

    try:
        checker = get_voikko()
    except (ImportError, OSError, RuntimeError):
        app.logger.warning('Voikon käynnistys epäonnistui.')
        return jsonify(error='Voikkoa ei saatu käynnistettyä. Tarkista asennusohje ja sanasto.'), 503

    try:
        issues = check_text(text, checker) if mode == 'spelling' else find_compounds(text, checker)
        return jsonify(issues=issues)
    except Exception:
        app.logger.exception('Voikon tarkistus epäonnistui.')
        return jsonify(error='Tekstin tarkistus epäonnistui.'), 503
    finally:
        try:
            checker.terminate()
        except Exception:
            app.logger.exception('Voikon resurssien vapauttaminen epäonnistui.')


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
