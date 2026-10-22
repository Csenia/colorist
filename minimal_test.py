from flask import Flask

app = Flask(__name__)

@app.route('/')
def index():
    return '<h1>Работает!</h1>'

if __name__ == '__main__':
    print('>>> Запускаю минимальный Flask...', flush=True)
    app.run(debug=False, host='127.0.0.1', port=5000)