from sqlalchemy import Column,Date,ForeignKey,String,Boolean,DateTime
from datetime import datetime
from database.database import Base
from src.models.admin import DEPT,ADMIN

class EMPLOYEE(Base):
    __tablename__ = "employee"
    emp_id = Column(String(100),primary_key=True,nullable=False)
    admin_id = Column(String(100),ForeignKey(ADMIN.admin_id),nullable=False)
    dept_id = Column(String(100),ForeignKey(DEPT.dept_id),nullable=False)
    emp_name = Column(String(100),nullable=False)
    emp_desk_no = Column(String(100),nullable=False)
    email = Column(String(100),nullable=False)
    password = Column(String(100),nullable=True)
    isActive = Column(Boolean,default=True,nullable=False)
    isVerified = Column(Boolean,default=False,nullable=False)
    isDeleted = Column(Boolean,default=False,nullable=False)
    createdAt = Column(DateTime,default=datetime.now,nullable=False)
    modifiedAt = Column(DateTime,default=datetime.now,onupdate=datetime.now,nullable=False)

class EMPLOYEE_INFO(Base):
    __tablename__ = "employee_info"
    id = Column(String(100),primary_key=True,nullable=False)
    emp_id = Column(String(100),ForeignKey('employee.emp_id'),nullable=False)
    gender = Column(String(100),nullable=False)
    age = Column(String(100),nullable=False)
    address = Column(String(200),nullable=False)
    city = Column(String(100),nullable=False)
    state = Column(String(100),nullable=False)
    contact_no = Column(String(100),nullable=False)
    profile_picture = Column(String(255),nullable=True)
    documents = Column(String(500),nullable=True)
    createdAt = Column(DateTime,default=datetime.now,nullable=False)
    modifiedAt = Column(DateTime,default=datetime.now,onupdate=datetime.now,nullable=False)

class EMPLOYEE_WORKSPACE(Base):
    __tablename__ = "employee_workspace"
    id = Column(String(100),primary_key=True,nullable=False)
    emp_id = Column(String(100),ForeignKey('employee.emp_id'),nullable=False)
    branch_no = Column(String(100),ForeignKey(DEPT.branch_no),nullable=False)
    dept_id = Column(String(100),ForeignKey(DEPT.dept_id),nullable=True)
    joining_date = Column(DateTime,nullable=False)
    hire_date = Column(DateTime,nullable=False)
    experience = Column(String(100),nullable=False)
    salary = Column(String(100),nullable=False)
    designation = Column(String(100),nullable=False)
    createdAt = Column(DateTime,default=datetime.now,nullable=False)
    modifiedAt = Column(DateTime,default=datetime.now,onupdate=datetime.now,nullable=False)

class LEAVE(Base):
    __tablename__ = "leave_details"
    leave_id = Column(String(100),primary_key=True,nullable=False)
    emp_id = Column(String(100),ForeignKey('employee.emp_id'),nullable=False)
    leave_type = Column(String(100),nullable=False)
    start_date = Column(DateTime,nullable=False)
    end_date = Column(DateTime,nullable=False)
    reason = Column(String(500),nullable=False)
    status = Column(String(50),default="PENDING",nullable=False)
    approved_by = Column(String(100),ForeignKey(ADMIN.admin_id),nullable=True)
    createdAt = Column(DateTime,default=datetime.now,nullable=False)
    modifiedAt = Column(DateTime,default=datetime.now,onupdate=datetime.now,nullable=False)


