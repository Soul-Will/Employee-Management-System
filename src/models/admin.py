from sqlalchemy import Column,String,ForeignKey,Boolean,DateTime
from datetime import datetime
from database.database import Base

class ADMIN(Base):
    __tablename__ = "admin_details"
    admin_id = Column(String(100),primary_key=True,nullable=False)
    name = Column(String(100),nullable=False)
    email = Column(String(100),nullable=False)
    password = Column(String(100),nullable=False)
    isActive = Column(Boolean,default=True,nullable=False)
    isVerified = Column(Boolean,default=False,nullable=False)
    isDeleted = Column(Boolean,default=False,nullable=False)
    createdAt = Column(DateTime,default=datetime.now,nullable=False)
    modifiedAt = Column(DateTime,default=datetime.now,onupdate=datetime.now,nullable=False)

class OTP(Base):
    __tablename__ = "otp_details"
    otp_id = Column(String(100),nullable=False,primary_key=True)
    verification_id = Column(String(100),nullable=False)
    email = Column(String(100),nullable=False)
    otp = Column(String(6),nullable=False)
    createdAt = Column(DateTime,default=datetime.now,nullable=False)
    modifiedAt = Column(DateTime,default=datetime.now,onupdate=datetime.now,nullable=False)

class DEPT(Base):
    __tablename__ = "department_details"
    dept_id = Column(String(100),nullable=False,primary_key=True)
    admin_id = Column(String(100),ForeignKey("admin_details.admin_id"),nullable=False)
    branch_no = Column(String(100),nullable=False,unique=True)
    dept_name = Column(String(100),nullable=False)
    branch = Column(String(100),nullable=False)
    branch_location = Column(String(100),nullable=False)
    createdAt = Column(DateTime,default=datetime.now,nullable=False)
    modifiedAt = Column(DateTime,default=datetime.now,onupdate=datetime.now,nullable=False)
