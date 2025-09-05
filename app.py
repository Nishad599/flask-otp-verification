from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import smtplib
import random
import string
import sqlite3
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from werkzeug.security import generate_password_hash, check_password_hash
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'  # Change this in production

# Email configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "cdac.mum.dbda@gmail.com"  # Replace with your Gmail
SENDER_PASSWORD = "iyit rfmt snmx cumt"  # Replace with your Gmail App Password

class Database:
    def __init__(self):
        self.init_db()
    
    def init_db(self):
        conn = sqlite3.connect('app.db')
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                is_verified BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # OTP table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS otp_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                otp TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                used BOOLEAN DEFAULT FALSE
            )
        ''')
        
        conn.commit()
        conn.close()

class OTPService:
    @staticmethod
    def generate_otp(length=6):
        return ''.join(random.choices(string.digits, k=length))
    
    @staticmethod
    def send_email_otp(email, otp):
        try:
            message = MIMEMultipart()
            message["From"] = SENDER_EMAIL
            message["To"] = email
            message["Subject"] = "Email Verification - Your OTP Code"
            
            body = f"""
            <html>
                <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center;">
                        <h1 style="color: white; margin: 0;">Email Verification</h1>
                    </div>
                    <div style="padding: 30px; background-color: #f8f9fa;">
                        <h2 style="color: #333;">Your OTP Code</h2>
                        <div style="background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; margin: 20px 0;">
                            <p style="margin: 0; color: #666;">Your verification code is:</p>
                            <h1 style="font-size: 48px; color: #667eea; margin: 10px 0; letter-spacing: 8px;">{otp}</h1>
                        </div>
                        <p style="color: #666; margin: 20px 0;">This code will expire in <strong>10 minutes</strong>.</p>
                        <p style="color: #666; font-size: 14px;">If you didn't request this code, please ignore this email.</p>
                    </div>
                </body>
            </html>
            """
            
            message.attach(MIMEText(body, "html"))
            
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(message)
            server.quit()
            
            return True
        except Exception as e:
            print(f"Email sending failed: {str(e)}")
            return False
    
    @staticmethod
    def store_otp(email, otp):
        conn = sqlite3.connect('app.db')
        cursor = conn.cursor()
        
        expires_at = datetime.now() + timedelta(minutes=10)
        
        cursor.execute('''
            INSERT INTO otp_records (email, otp, expires_at)
            VALUES (?, ?, ?)
        ''', (email, otp, expires_at))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def verify_otp(email, otp):
        conn = sqlite3.connect('app.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id FROM otp_records 
            WHERE email = ? AND otp = ? AND expires_at > ? AND used = FALSE
            ORDER BY created_at DESC LIMIT 1
        ''', (email, otp, datetime.now()))
        
        result = cursor.fetchone()
        
        if result:
            # Mark OTP as used
            cursor.execute('UPDATE otp_records SET used = TRUE WHERE id = ?', (result[0],))
            conn.commit()
            conn.close()
            return True
        
        conn.close()
        return False

class UserService:
    @staticmethod
    def create_user(email, password):
        conn = sqlite3.connect('app.db')
        cursor = conn.cursor()
        
        password_hash = generate_password_hash(password)
        
        try:
            cursor.execute('''
                INSERT INTO users (email, password_hash)
                VALUES (?, ?)
            ''', (email, password_hash))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False
    
    @staticmethod
    def verify_user(email):
        conn = sqlite3.connect('app.db')
        cursor = conn.cursor()
        
        cursor.execute('UPDATE users SET is_verified = TRUE WHERE email = ?', (email,))
        conn.commit()
        conn.close()
    
    @staticmethod
    def authenticate_user(email, password):
        conn = sqlite3.connect('app.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT password_hash, is_verified FROM users WHERE email = ?', (email,))
        result = cursor.fetchone()
        conn.close()
        
        if result and check_password_hash(result[0], password):
            return {'authenticated': True, 'verified': result[1]}
        return {'authenticated': False, 'verified': False}

# Initialize database
db = Database()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    if 'user_email' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/verify-email')
def verify_email():
    return render_template('verify_email.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user_email=session['user_email'])

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully!', 'success')
    return redirect(url_for('index'))

# API Routes
@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password required'})
    
    if UserService.create_user(email, password):
        # Generate and send OTP
        otp = OTPService.generate_otp()
        OTPService.store_otp(email, otp)
        
        if OTPService.send_email_otp(email, otp):
            session['pending_verification_email'] = email
            return jsonify({'success': True, 'message': 'Registration successful! Check your email for OTP.'})
        else:
            return jsonify({'success': False, 'message': 'Registration successful but failed to send OTP. Please try again.'})
    else:
        return jsonify({'success': False, 'message': 'Email already exists'})

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    result = UserService.authenticate_user(email, password)
    
    if result['authenticated']:
        if result['verified']:
            session['user_email'] = email
            return jsonify({'success': True, 'message': 'Login successful!', 'redirect': '/dashboard'})
        else:
            # Send OTP for verification
            otp = OTPService.generate_otp()
            OTPService.store_otp(email, otp)
            OTPService.send_email_otp(email, otp)
            session['pending_verification_email'] = email
            return jsonify({'success': True, 'message': 'Please verify your email first!', 'redirect': '/verify-email'})
    else:
        return jsonify({'success': False, 'message': 'Invalid email or password'})

@app.route('/api/verify-otp', methods=['POST'])
def api_verify_otp():
    data = request.get_json()
    otp = data.get('otp')
    email = session.get('pending_verification_email')
    
    if not email:
        return jsonify({'success': False, 'message': 'No pending verification'})
    
    if OTPService.verify_otp(email, otp):
        UserService.verify_user(email)
        session['user_email'] = email
        session.pop('pending_verification_email', None)
        return jsonify({'success': True, 'message': 'Email verified successfully!', 'redirect': '/dashboard'})
    else:
        return jsonify({'success': False, 'message': 'Invalid or expired OTP'})

@app.route('/api/resend-otp', methods=['POST'])
def api_resend_otp():
    email = session.get('pending_verification_email')
    
    if not email:
        return jsonify({'success': False, 'message': 'No pending verification'})
    
    otp = OTPService.generate_otp()
    OTPService.store_otp(email, otp)
    
    if OTPService.send_email_otp(email, otp):
        return jsonify({'success': True, 'message': 'OTP sent successfully!'})
    else:
        return jsonify({'success': False, 'message': 'Failed to send OTP'})

if __name__ == '__main__':
    app.run(debug=True)