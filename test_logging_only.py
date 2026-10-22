print('>>> 1. Старт', flush=True)

from dotenv import load_dotenv
load_dotenv()
print('>>> 2. dotenv OK', flush=True)

from flask import Flask
from config import Config
print('>>> 3. Flask и Config OK', flush=True)

app = Flask(__name__)
app.config.from_object(Config)
print('>>> 4. app создан', flush=True)

from logging_setup import setup_logging
print('>>> 5. import setup_logging OK', flush=True)

setup_logging(app)
print('>>> 6. setup_logging выполнен', flush=True)

@app.route('/')
def index():
    return 'OK'

if __name__ == '__main__':
    print('>>> 7. Запускаю app.run на порту 5002', flush=True)
    app.run(debug=False, host='127.0.0.1', port=5002, use_reloader=False)