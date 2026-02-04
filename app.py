from flask import Flask
from affirmations import get_affirmations

app = Flask(__name__)

@app.route('/')
def home():
    return "welcome to homepage"

@app.route('/random')
def random_affirmation():
    return get_affirmations()

if __name__ == '__main__':
    app.run()