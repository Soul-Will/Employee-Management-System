from database.database import SessionLocal
from src.models.admin import DEPT
from fastapi import HTTPException
import uuid

def find_same_branch_number(branch_no:str):
    db = SessionLocal()
    try:
        find_data = db.query(DEPT).filter(DEPT.branch_no == branch_no).first()
        if find_data:
            raise HTTPException(status_code=400,detail="Same Branch Number Found")
        if not branch_no.isdigit():
            raise HTTPException(status_code=400,detail="Branch Number Should be Digit")
    finally:
        db.close()

def find_same_branch_name(branch:str):
    db = SessionLocal()
    try:
        find_data = db.query(DEPT).filter(DEPT.branch == branch.upper()).first()
        if find_data:
            raise HTTPException(status_code=400,detail="Same Branch Name Found")
    finally:
        db.close()

def find_same_branch_location(branch_location:str):
    db = SessionLocal()
    try:
        find_data = db.query(DEPT).filter(DEPT.branch_location == branch_location.upper()).first()
        if find_data:
            raise HTTPException(status_code=400,detail="Same Branch Location Found")
    finally:
        db.close()

def find_same_department_name(dept_name:str, branch_location:str):
    db = SessionLocal()
    try:
        find_data = db.query(DEPT).filter(
            DEPT.dept_name == dept_name.upper(),
            DEPT.branch_location == branch_location.upper()
        ).first()
        if find_data:
            return find_data.dept_id
        else:
            return str(uuid.uuid4())
    finally:
        db.close()