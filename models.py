from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import pymysql
from config import Config

# Set up the MySQL connection
def get_db_connection():
    connection = pymysql.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DB,
        cursorclass=pymysql.cursors.DictCursor
    )
    return connection

class User:
    @staticmethod
    def get_by_email(email):
        connection = get_db_connection()
        cur = connection.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", [email])
        user = cur.fetchone()
        cur.close()
        connection.close()
        return user

    @staticmethod
    def create(name, email, password):
        connection = get_db_connection()
        cur = connection.cursor()
        hashed_password = generate_password_hash(password)
        cur.execute("INSERT INTO users(name, email, password) VALUES(%s, %s, %s)", 
                    (name, email, hashed_password))
        connection.commit()
        cur.close()
        connection.close()

class ParkingSpace:
    @staticmethod
    def get_all():
        connection = get_db_connection()
        cur = connection.cursor()
        cur.execute("""
            SELECT ps.id, ps.space_number, 
                   CASE WHEN r.id IS NULL THEN 'free' ELSE 'taken' END as status
            FROM parking_spaces ps
            LEFT JOIN reservations r ON ps.id = r.space_id AND 
                                       r.end_time > NOW()
            ORDER BY ps.space_number
        """)
        spaces = cur.fetchall()
        cur.close()
        connection.close()
        return spaces

    @staticmethod
    def get_by_id(space_id):
        connection = get_db_connection()
        cur = connection.cursor()
        cur.execute("""
            SELECT ps.* FROM parking_spaces ps
            LEFT JOIN reservations r ON ps.id = r.space_id AND 
                                     r.end_time > NOW()
            WHERE ps.id = %s AND r.id IS NULL
        """, [space_id])
        space = cur.fetchone()
        cur.close()
        connection.close()
        return space

class Reservation:
    @staticmethod
    def create(user_id, space_id, hours):
        start_time = datetime.now()
        end_time = start_time + timedelta(hours=hours)
        connection = get_db_connection()
        cur = connection.cursor()
        cur.execute("""
            INSERT INTO reservations(user_id, space_id, start_time, end_time) 
            VALUES(%s, %s, %s, %s)
        """, (user_id, space_id, start_time, end_time))
        reservation_id = cur.lastrowid
        connection.commit()
        cur.close()
        connection.close()
        return reservation_id, start_time, end_time

    @staticmethod
    def get_by_user(user_id):
        connection = get_db_connection()
        cur = connection.cursor()
        cur.execute("""
            SELECT r.id, r.start_time, r.end_time, ps.space_number
            FROM reservations r
            JOIN parking_spaces ps ON r.space_id = ps.id
            WHERE r.user_id = %s
            ORDER BY r.start_time DESC
        """, [user_id])
        reservations = cur.fetchall()
        cur.close()
        connection.close()
        return reservations or [] 
    @staticmethod
    def get_active_by_user(user_id):
        """Get all active reservations for a specific user"""
        from datetime import datetime

        # Assuming you have a database connection established somewhere
        # and a cursor object is available
        connection = get_db_connection()

        cursor = connection.cursor()

        query = """
        SELECT r.*, p.space_number 
        FROM reservations r
        JOIN parking_spaces p ON r.space_id = p.id
        WHERE r.user_id = %s AND r.end_time > %s
        ORDER BY r.start_time DESC
        """

        cursor.execute(query, (user_id, datetime.now()))
        reservations = cursor.fetchall()
        cursor.close()

        return reservations