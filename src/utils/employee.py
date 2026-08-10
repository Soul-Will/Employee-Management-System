from database.database import SessionLocal
from fastapi import HTTPException
from src.models.employee import EMPLOYEE,EMPLOYEE_INFO,EMPLOYEE_WORKSPACE
from src.models.admin import DEPT,OTP,ADMIN
from datetime import timedelta,timezone,datetime

db = SessionLocal()

def check_branch_number(branch_no:str):
    find_same_branch_no = db.query(DEPT).filter(DEPT.branch_no == branch_no).first()
    if not branch_no.isdigit():
        raise HTTPException(status_code=400,detail="Branch Number must be Digit")
    if not find_same_branch_no:
        raise HTTPException(status_code=400,detail="Branch Number Not Found")
    
def check_employee_name(name:str):
    if not name.isalpha():
        raise HTTPException(status_code=400,detail="Employee Name Must contain Alphabet")

def check_employee_desk_number(desk_no:str):
    find_same_desk_no = db.query(EMPLOYEE).filter(EMPLOYEE.emp_desk_no == desk_no).first()
    if find_same_desk_no:
        if find_same_desk_no.isActive == True and find_same_desk_no.isVerified == False and find_same_desk_no.isDeleted == False:
            raise HTTPException(status_code=400,detail="The Desk is Booked But Employee Email is not verified")
        if find_same_desk_no.isActive == True and find_same_desk_no.isVerified == True and find_same_desk_no.isDeleted == False:
            raise HTTPException(status_code=400,detail="This Desk is Occupied")
    
def check_email(email:str):
    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.email == email).first()
    if find_data:
        if find_data.isActive == True and find_data.isVerified == True:
            raise HTTPException(status_code=400,detail="Email Already In Use")
        if find_data.isActive == True and find_data.isVerified == False:
            raise HTTPException(status_code=400,detail="Email Aleardy In Use But Verification Pending")
        if find_data.isActive == False and find_data.isDeleted == True:
            raise HTTPException(status_code=400,detail="Email Found But Not In Use")

def check_gender(text:str):
    if text == "MALE" or text == "FEMALE":
        return True
    else:
        raise HTTPException(status_code=400,detail="Gender Should Either be Male or Female")

def check_age_criteria(age:str):
    if not age.isdigit():
        raise HTTPException(status_code=400,detail="Age Should be Number")

def  check_phone_pattern(phone:str):
    if not phone.isdigit():
        raise HTTPException(status_code=400,detail="Phone Number Must Be In Digit Only")
    if not len(phone) == 10:
        raise HTTPException(status_code=400,detail="Phone Number Length Should be of 10 Digit")

def check_hire_date(hire_date:str):
    try:
        parse_date = datetime.strptime(hire_date, "%Y-%m-%d")
        if parse_date > datetime.now():
            raise HTTPException(status_code=400,detail="Future Dates Cannot be Added")
        return parse_date
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.") 

def check_joining_date(joining_date:str,hire_date):
    try:
        parse_date = datetime.strptime(joining_date,"%Y-%m-%d")
        if hire_date > parse_date:
            raise HTTPException(status_code=400,detail="Joining Date Should not be lesser than Hire Date")
        return parse_date
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")

def check_experience(expr:str):
    if not expr.isdigit():
        raise HTTPException(status_code=400,detail="Experience Should be in Digit")

def check_salary(sal:str):
    if not sal.isdigit():
        raise HTTPException(status_code=400,detail="Salary Should be in Digit")

def check_designation(desi:str):
    if desi.isdigit():
        raise HTTPException(status_code=400,detail="Designation Should Not be Digit")

from src.utils.admin import decode_token

def verify_employee_token(token: str):
    info = decode_token(token)
    emp_id = info.get("id")
    db.expire_all()
    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.emp_id == emp_id, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Invalid Employee Token")
    return info


def check_leave_dates(start_date_str: str, end_date_str: str):
    try:
        start_d = datetime.strptime(start_date_str, "%Y-%m-%d")
        end_d = datetime.strptime(end_date_str, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format for leaves. Use YYYY-MM-DD.")
    if start_d > end_d:
        raise HTTPException(status_code=400, detail="Start Date cannot be after End Date.")
    return start_d, end_d


