# Flask OTP Email Verification System

A secure, modern email-based OTP (One-Time Password) verification system built with Flask, featuring a dark ChatGPT-inspired UI and robust authentication flow.

## Features

- **Email OTP Verification**: Secure 6-digit OTP codes sent via Gmail SMTP
- **User Authentication**: Complete registration, login, and session management
- **Modern Dark UI**: ChatGPT-inspired dark theme with responsive design
- **Security Features**: 
  - Password hashing with Werkzeug
  - OTP expiration (10 minutes)
  - Session-based authentication
  - SQL injection prevention
- **Email Integration**: Gmail SMTP with App Password support
- **Database**: SQLite with automatic schema creation
- **Mobile Responsive**: Works on all devices and screen sizes

## Demo

Users can:
1. Register with any email address
2. Receive OTP codes via email
3. Verify their email address
4. Access protected dashboard
5. Manage their account

## Requirements

- Python 3.8+
- Gmail account with App Password enabled
- Modern web browser

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd flask-otp-verification
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Gmail Configuration

**Enable 2-Factor Authentication:**
1. Go to [Google Account Settings](https://myaccount.google.com/)
2. Security → 2-Step Verification → Enable

**Generate App Password:**
1. Security → App passwords
2. Select app: "Mail"
3. Select device: "Other" → Type "Flask OTP App"
4. Copy the 16-character password

### 3. Configure Email Settings

Edit `app.py` and update these lines:

```python
# EMAIL CONFIG
SENDER_EMAIL = "your-email@gmail.com"        # Your Gmail address
SENDER_PASSWORD = "abcd efgh ijkl mnop"      # 16-character App Password
```

### 4. Run the Application

```bash
python app.py
```

Visit `http://127.0.0.1:5000` to access the application.

## Installation

### Dependencies

```txt
Flask==3.0.0
Werkzeug==3.0.1
```

### File Structure

```
flask-otp-verification/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   ├── base.html         # Base template with dark theme
│   ├── index.html        # Landing page
│   ├── register.html     # User registration
│   ├── login.html        # User login
│   ├── verify_email.html # OTP verification
│   └── dashboard.html    # User dashboard
├── app.db                # SQLite database (auto-created)
└── README.md            # This file
```

## Configuration

### Email Settings

The system uses Gmail SMTP by default. To use other email providers:

```python
# For Outlook/Hotmail
SMTP_SERVER = "smtp-mail.outlook.com"
SMTP_PORT = 587

# For Yahoo
SMTP_SERVER = "smtp.mail.yahoo.com"
SMTP_PORT = 587
```

### Security Settings

```python
# Change secret key in production
app.secret_key = 'your-super-secret-production-key'

# OTP expiration time (default: 10 minutes)
expires_at = datetime.now() + timedelta(minutes=10)

# OTP length (default: 6 digits)
def generate_otp(length=6):
    return str(random.randint(100000, 999999))
```

### Database Configuration

Default uses SQLite. For production, consider PostgreSQL:

```python
# PostgreSQL example
import os
from sqlalchemy import create_engine

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///app.db')
```

## API Endpoints

### Authentication Routes

- `GET /` - Landing page
- `GET /register` - Registration form
- `GET /login` - Login form
- `GET /verify-email` - OTP verification form
- `GET /dashboard` - Protected user dashboard
- `GET /logout` - Logout and clear session

### API Routes

- `POST /api/register` - User registration
- `POST /api/login` - User authentication
- `POST /api/verify-otp` - OTP verification
- `POST /api/resend-otp` - Resend OTP code

### Request/Response Examples

**Registration:**
```json
POST /api/register
{
  "email": "user@example.com",
  "password": "securepassword"
}

Response:
{
  "success": true,
  "message": "Registration successful! Check your email for OTP."
}
```

**OTP Verification:**
```json
POST /api/verify-otp
{
  "otp": "123456"
}

Response:
{
  "success": true,
  "message": "Email verified successfully!"
}
```

## Customization

### UI Theme

The dark theme can be customized in `templates/base.html`:

```css
/* Main colors */
body { background: #0f0f0f; }           /* Dark background */
.card-custom { background: #1e1e1e; }   /* Card background */
.btn-primary-custom { background: #10a37f; } /* Accent color */
```

### Email Templates

Customize email content in the `send_otp_email` function:

```python
def send_otp_email(email, otp):
    html_body = f"""
    <html>
        <body>
            <h1>Your Custom Brand</h1>
            <p>Your OTP: <strong>{otp}</strong></p>
        </body>
    </html>
    """
```

### OTP Settings

```python
# Change OTP length
def generate_otp(length=4):  # 4-digit OTP
    return str(random.randint(1000, 9999))

# Change expiration time
expires_at = datetime.now() + timedelta(minutes=5)  # 5 minutes
```

## Rate Limits & Costs

### Gmail Free Tier
- **500 emails per day** per Gmail account
- Perfect for small to medium applications
- No additional costs

### Scaling Options
- **Google Workspace**: 2,000 emails/day ($6/month)
- **SendGrid**: 100 emails/day free, paid plans available
- **Amazon SES**: $0.10 per 1,000 emails

## Production Deployment

### Environment Variables

```bash
export SECRET_KEY="your-production-secret-key"
export EMAIL_HOST="smtp.gmail.com"
export EMAIL_PORT="587"
export EMAIL_USER="your-email@gmail.com"
export EMAIL_PASSWORD="your-app-password"
export DATABASE_URL="postgresql://user:pass@host:port/db"
```

### Security Checklist

- [ ] Change default secret key
- [ ] Use environment variables for sensitive data
- [ ] Enable HTTPS in production
- [ ] Set up proper database with backups
- [ ] Implement rate limiting
- [ ] Add CSRF protection
- [ ] Set up logging and monitoring

### Docker Deployment

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## Troubleshooting

### Common Issues

**Email not sending:**
- Verify Gmail App Password is correct
- Ensure 2FA is enabled on Gmail
- Check SMTP settings

**Template not found:**
- Ensure all HTML files are in `templates/` folder
- Check file names match exactly

**Database errors:**
- Verify SQLite permissions
- Delete `app.db` and restart to recreate

**Session issues:**
- Clear browser cookies
- Check secret key configuration

### Debug Mode

```python
# Enable debug mode for development
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

## Integration Guide

### Adding to Existing Flask App

1. **Copy the OTP functions:**
```python
from your_otp_module import generate_otp, send_otp_email, verify_otp
```

2. **Add database tables:**
```python
# Add to your existing models
class User(db.Model):
    is_verified = db.Column(db.Boolean, default=False)

class OTP(db.Model):
    email = db.Column(db.String(255))
    otp = db.Column(db.String(6))
    expires_at = db.Column(db.DateTime)
```

3. **Copy the routes and templates**

### Adding to Django

```python
# views.py
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required

def send_otp_view(request):
    otp = generate_otp()
    send_mail(
        'Your OTP Code',
        f'Your OTP is: {otp}',
        'from@example.com',
        [request.user.email],
    )
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Add tests if applicable
5. Commit changes: `git commit -m 'Add feature'`
6. Push to branch: `git push origin feature-name`
7. Submit a pull request

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/

# Code formatting
black app.py
flake8 app.py
```

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Support

- **Documentation**: Check this README and inline comments
- **Issues**: Open an issue on GitHub
- **Email**: Contact for enterprise support

## Changelog

### v1.0.0
- Initial release
- Email OTP verification
- Dark UI theme
- User authentication
- Dashboard functionality

---

**Built with Flask & Bootstrap | Secure Email Verification Made Simple**