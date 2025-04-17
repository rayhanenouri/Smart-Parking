import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'hard-to-guess-string'
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = 'youyouy7ebsousou'  # Ensure this matches your MySQL root password
    MYSQL_DB = 'park'
    MYSQL_CURSORCLASS = 'DictCursor'