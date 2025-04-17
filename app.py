import os
from flask import Flask, render_template
import pymysql
import pymysql.cursors

from config import Config

app = Flask(__name__)  
app.config.from_object(Config)

# Set up the MySQL connection
def get_db_connection():
    connection = pymysql.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD'],
        database=app.config['MYSQL_DB'],
        cursorclass=pymysql.cursors.DictCursor
    )
    return connection

# Import and register blueprints
from routes.auth import auth_bp
from routes.parking import parking_bp
from routes.profile import profile_bp

app.register_blueprint(auth_bp)
app.register_blueprint(parking_bp)
app.register_blueprint(profile_bp)

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':  
    app.run(debug=True)