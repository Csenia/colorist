from dotenv import load_dotenv
load_dotenv()

from dotenv import load_dotenv
load_dotenv()

import os
from flask import Flask
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

print('>>> 1. Flask app создан', flush=True)

from logging_setup import setup_logging
print('>>> 2. import setup_logging OK', flush=True)

setup_logging(app)
print('>>> 3. setup_logging выполнен', flush=True)

@app.route('/')
def index():
    return 'Работает!'

if __name__ == '__main__':
    print('>>> 4. app.run', flush=True)
    app.run(debug=False, host='127.0.0.1', port=5001)