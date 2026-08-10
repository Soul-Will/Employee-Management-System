from passlib.context import CryptContext
from database.database import SessionLocal
from fastapi import HTTPException,status
from src.models.admin import ADMIN,DEPT,OTP
import re
import random
from config import SENDER_MAIL,PASSWORD,SEC_KEY,ALGO
import jwt
from datetime import datetime,timedelta,timezone
db = SessionLocal()

pwd_content = CryptContext(schemes=['bcrypt'],deprecated = "auto")

def find_same_email(email:str):
    find_data = db.query(ADMIN).filter(ADMIN.email == email).first()
    if find_data:
        if find_data.isActive == True and find_data.isVerified == True:
            raise HTTPException(status_code=400,detail="Email Already In Use")
        if find_data.isActive == True and find_data.isVerified == False:
            raise HTTPException(status_code=400,detail="Email Aleardy In Use But Verification Pending")
        if find_data.isActive == False and find_data.isDeleted == True:
            raise HTTPException(status_code=400,detail="Email Found But Not In Use")

def find_same_username(name:str):
    find_data = db.query(ADMIN).filter(name == ADMIN.name).first()
    if find_data:
        if find_data.isActive == True or find_data.isVerified == True:
            raise HTTPException(status_code=400,detail="Username Already In Use")
        if find_data.isActive == False and find_data.isDeleted == True:
            raise HTTPException(status_code=400,detail="Same Username Found But Not In Use")

def username_validation(name:str):
    if not len(name) >= 8 or not re.match("^[a-zA-Z0-9_-]+$", name):
        raise HTTPException(status_code=400,detail="Username Criteria doesn't Match")

def password_validation(password:str):
    pattern = "^.*(?=.*[0-9])(?=.*[a-z])(?=.*[A-Z])(?=.*[@#$%^&+=]).*$"
    if not len(password) >= 8 or not re.findall(pattern,password):
        raise HTTPException(status_code=400,detail="Password Criteria doesn't Match")
    
def generate_otp():
    generated_otp = random.randint(100000,999999)
    print("=================================")
    print(f"Generated OTP is {generated_otp}")
    print("=================================")
    return generated_otp

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_email(receiver, subject, body):

    # SMTP Configuration (for Gmail)
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    smtp_user = SENDER_MAIL
    smtp_pass = PASSWORD

    #build the mail system to send someone
    msg = MIMEMultipart()
    msg['From'] = SENDER_MAIL
    msg['To'] = receiver
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    #now try to send the mail to receiver 

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.sendmail(SENDER_MAIL, receiver, msg.as_string())
        print("Email sent successfully!")
    except Exception as e:
        print(f"Error: {e}")

def passchecker(enter_password:str,password:str):
    if pwd_content.verify(enter_password,password):
        return True
    else:
        raise HTTPException(status_code=400,detail="Incorrect Password")

def get_token(id:str,name:str,email:str,role:str="admin"):
    payload = {
        "id" : id,
        "name" : name,
        "email" : email,
        "role" : role,
        "exp" : datetime.now(timezone.utc) + timedelta(days=30)
    }
    access_token = jwt.encode(payload,SEC_KEY,algorithm= ALGO)
    return access_token


def decode_token(token:str):
    try:
        payload = jwt.decode(token,SEC_KEY,algorithms= ALGO)
        id = payload.get("id")
        name = payload.get("name")
        email = payload.get("email")
        if not id or not name or not email:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Invalid Token")
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Token Expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="Invalid Token")
    
def verify_token(token:str):
    info = decode_token(token)
    admin_id = info.get("id")
    db.expire_all()
    find_data = db.query(ADMIN).filter(admin_id == ADMIN.admin_id, ADMIN.isActive == True,ADMIN.isVerified == True,ADMIN.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400,detail="Invalid Token")
    return info

