from fastapi import APIRouter, Header, HTTPException, Query, Depends, File, UploadFile
from database.database import SessionLocal
from src.models.admin import DEPT, ADMIN, OTP
from src.models.employee import EMPLOYEE, EMPLOYEE_INFO, EMPLOYEE_WORKSPACE, LEAVE
from src.schema.employee import (
    RegisterNewEmployee, EmployeeLoginSchema, EmployeeForgetPasswordSchema,
    AddEmployeePersonalInfo, AddEmployeeWorkspaceInfo, DisplayEmployeeData,
    PatchEmployeeDataSchema, ApplyLeaveSchema
)
from src.utils.employee import (
    check_branch_number, check_email, check_employee_desk_number, check_employee_name,
    check_gender, check_age_criteria, check_phone_pattern, check_hire_date,
    check_joining_date, check_experience, check_salary, check_designation,
    verify_employee_token, check_leave_dates
)
from src.utils.admin import verify_token, generate_otp, send_email, passchecker, pwd_content, get_token
import uuid
import os
from typing import Optional

db = SessionLocal()

employee_api = APIRouter()

# ----------------- EMPLOYEE AUTHENTICATION -----------------

@employee_api.post("/register_new_employee")
def register_new_employee(details: RegisterNewEmployee, token: str = Header(...)):
    admin_details = verify_token(token)
    admin_id_from_token = admin_details.get("id")

    check_branch_number(details.branch_no)
    check_email(details.email)
    check_employee_desk_number(details.emp_desk_no)
    check_employee_name(details.emp_name)
    
    dept = db.query(DEPT).filter(DEPT.branch_no == details.branch_no).first()
    if not dept:
        raise HTTPException(status_code=400, detail="Department not found for the given branch number")
    
    password_hash = pwd_content.hash(details.password) if details.password else None

    new_data = EMPLOYEE(
        emp_id = str(uuid.uuid4()),
        admin_id = admin_id_from_token,
        dept_id = dept.dept_id,
        emp_name = details.emp_name,
        emp_desk_no = details.emp_desk_no,
        email = details.email,
        password = password_hash
    )

    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return "Employee Register Successfully"

@employee_api.post("/login")
def employee_login(credentials: EmployeeLoginSchema):
    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.email == credentials.email, EMPLOYEE.isActive == True, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Employee Not Found")
    if not find_data.isVerified:
        raise HTTPException(status_code=400, detail="Email Verification Pending")
    if not find_data.password:
        raise HTTPException(status_code=400, detail="Password not set. Please reset your password.")
    passchecker(credentials.password, find_data.password)
    access_token = get_token(find_data.emp_id, find_data.emp_name, find_data.email, role="employee")
    return {"Access Token": access_token}

@employee_api.get("/logout")
def employee_logout(token: str = Header(...)):
    verify_employee_token(token)
    return {"Message": "Employee Logout Successful"}

@employee_api.post("/forget_password_and_generate_otp")
def employee_forget_password_and_generate_otp(email: str):
    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.email == email, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Employee Email Not Found")
    generated_otp = generate_otp()
    send_email(find_data.email, "Employee Verification OTP for Forget Password", f"Verification OTP for Forget Password is {generated_otp}")
    new_otp = OTP(
        otp_id = str(uuid.uuid4()),
        verification_id = find_data.emp_id,
        email = find_data.email,
        otp = str(generated_otp)
    )
    db.add(new_otp)
    db.commit()
    db.refresh(new_otp)
    return "OTP Generated Successfully For Employee Password Reset"

def employee_forget_password_verify_otp(email: str, otp: str):
    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.email == email, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Employee Email Not Found")
    otp_data = db.query(OTP).filter(OTP.otp == otp, OTP.email == email).first()
    if not otp_data:
        raise HTTPException(status_code=400, detail="OTP Doesn't Match")
    db.delete(otp_data)
    db.commit()
    return find_data.email

@employee_api.put("/forget_password_set_new_password")
def employee_forget_password_set_new_password(new_password: EmployeeForgetPasswordSchema, email: str = Depends(employee_forget_password_verify_otp)):
    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.email == email, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Employee Not Found")
    if new_password.password != new_password.confirm_password:
        raise HTTPException(status_code=400, detail="New Password And Confirm Password Are Not Same")
    find_data.password = pwd_content.hash(new_password.confirm_password)
    db.commit()
    db.refresh(find_data)
    return "Password Changed Successfully"

# ----------------- OTP VERIFICATION -----------------

@employee_api.post("/generate_otp_to_verfiy_employee_email")
def generate_otp_to_verfiy_employee_email(email : str, token : str = Header(...)):
    admin_details = verify_token(token)
    admin_id = admin_details.get("id")
    
    find_data = db.query(EMPLOYEE).filter(email == EMPLOYEE.email, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == False, EMPLOYEE.isDeleted == False).first()
    if db.query(EMPLOYEE).filter(email == EMPLOYEE.email,EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False).first():
        raise HTTPException(status_code=400,detail="Email Already Verified")
    if not find_data:
        raise HTTPException(status_code=400,detail="Email Not Found")
    
    generated_otp = generate_otp()

    new_otp = OTP(
        otp_id = str(uuid.uuid4()),
        verification_id = admin_id,
        email = find_data.email,
        otp = str(generated_otp)
    )

    send_email(find_data.email,"Employee Email Verification OTP",f"Generated OTP for Verification is {generated_otp}")

    db.add(new_otp)
    db.commit()
    db.refresh(new_otp)
    return "OTP Generated Successfully"

@employee_api.get("/verify_otp_for_email_employee")
def verify_otp_for_email_employee(email:str,otp:str,token:str = Header(...)):
    admin_details = verify_token(token)
    
    find_data = db.query(EMPLOYEE).filter(email == EMPLOYEE.email, EMPLOYEE.isActive == True,EMPLOYEE.isVerified == False, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400,detail="Employee Not Found")
    find_otp = db.query(OTP).filter(email == OTP.email, otp == OTP.otp).first()
    if not find_otp:
        raise HTTPException(status_code=400,detail="OTP doesn't Match")
    find_data.isVerified = True
    db.delete(find_otp)
    db.commit()
    db.refresh(find_data)
    return "Email Verification Done Successfully"

# ----------------- EMPLOYEE DATA MANAGEMENT -----------------

@employee_api.post("/add_employee_info")
def add_employee_info(emp_id : str, emp_info : AddEmployeePersonalInfo, token : str = Header(...)):
    verify_token(token)
    
    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.emp_id == emp_id, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400,detail="Employee Record Not Found")
    if db.query(EMPLOYEE_INFO).filter(EMPLOYEE_INFO.emp_id == emp_id).first():
        raise HTTPException(status_code=400,detail="Employee Record Already Available")
    
    check_gender(emp_info.gender.upper())
    check_age_criteria(emp_info.age)
    check_phone_pattern(emp_info.contact_no)

    new_data = EMPLOYEE_INFO(
        id = str(uuid.uuid4()),
        emp_id = find_data.emp_id,
        gender =  emp_info.gender.upper(),
        age = emp_info.age,
        address = emp_info.address.upper(),
        city = emp_info.city.upper(),
        state = emp_info.state.upper(),
        contact_no = emp_info.contact_no
    )
    
    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return {"Message": "Employee Info Added Successfully","Data":new_data}

@employee_api.post("/add_employee_workspace_details")
def add_employee_workspace_details(details : AddEmployeeWorkspaceInfo, token : str = Header(...)):
    verify_token(token)

    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.emp_id == details.emp_id, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400,detail="Employee Record Not Found")
    if db.query(EMPLOYEE_WORKSPACE).filter(EMPLOYEE_WORKSPACE.emp_id == details.emp_id).first():
        raise HTTPException(status_code=400,detail="Employee Record Already Available")
    
    check_branch_number(details.branch_no)
    hire_Date = check_hire_date(details.hire_date)
    joining_Date = check_joining_date(details.joining_date,hire_Date)
    check_experience(details.experience)
    check_salary(details.salary)
    check_designation(details.designation)

    dept_id = details.dept_id
    if not dept_id and details.branch_no:
        dept = db.query(DEPT).filter(DEPT.branch_no == details.branch_no).first()
        if dept:
            dept_id = dept.dept_id

    new_data = EMPLOYEE_WORKSPACE(
        id = str(uuid.uuid4()),
        emp_id = details.emp_id,
        branch_no = details.branch_no,
        dept_id = dept_id,
        joining_date = joining_Date,
        hire_date = hire_Date,
        experience = details.experience,
        salary = details.salary,
        designation = details.designation
    )

    db.add(new_data)
    db.commit()
    db.refresh(new_data)
    return {"Message":"Details Added Successfully","Data":new_data}

# ----------------- FILE UPLOADS -----------------

@employee_api.post("/upload_profile_picture")
def upload_profile_picture(file: UploadFile = File(...), token: str = Header(...)):
    emp_payload = verify_employee_token(token)
    emp_id = emp_payload.get("id")
    
    info_record = db.query(EMPLOYEE_INFO).filter(EMPLOYEE_INFO.emp_id == emp_id).first()
    if not info_record:
        raise HTTPException(status_code=400, detail="Employee Personal Info record not found. Please create info first.")
    
    os.makedirs(os.path.join("static", "profile_pictures"), exist_ok=True)
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join("static", "profile_pictures", filename)
    with open(filepath, "wb") as f:
        f.write(file.file.read())
        
    rel_path = f"/static/profile_pictures/{filename}"
    info_record.profile_picture = rel_path
    db.commit()
    db.refresh(info_record)
    return {"Message": "Profile Picture Uploaded Successfully", "profile_picture": rel_path}

@employee_api.post("/upload_documents")
def upload_documents(file: UploadFile = File(...), token: str = Header(...)):
    emp_payload = verify_employee_token(token)
    emp_id = emp_payload.get("id")
    
    info_record = db.query(EMPLOYEE_INFO).filter(EMPLOYEE_INFO.emp_id == emp_id).first()
    if not info_record:
        raise HTTPException(status_code=400, detail="Employee Personal Info record not found. Please create info first.")
    
    os.makedirs(os.path.join("static", "documents"), exist_ok=True)
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join("static", "documents", filename)
    with open(filepath, "wb") as f:
        f.write(file.file.read())
        
    rel_path = f"/static/documents/{filename}"
    info_record.documents = rel_path
    db.commit()
    db.refresh(info_record)
    return {"Message": "Document Uploaded Successfully", "document": rel_path}

# ----------------- PAGINATION, FILTERING & LISTING -----------------

@employee_api.get("/display_all_employee_data")
def display_all_employee_data(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    department_id: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("createdAt"),
    sort_order: Optional[str] = Query("asc"),
    token: str = Header(...)
):
    try:
        verify_token(token)
    except Exception:
        verify_employee_token(token)
        
    query = db.query(EMPLOYEE, EMPLOYEE_INFO, EMPLOYEE_WORKSPACE)\
        .join(EMPLOYEE_INFO, EMPLOYEE.emp_id == EMPLOYEE_INFO.emp_id)\
        .join(EMPLOYEE_WORKSPACE, EMPLOYEE.emp_id == EMPLOYEE_WORKSPACE.emp_id)\
        .filter(EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False)
        
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (EMPLOYEE.emp_name.ilike(pattern)) |
            (EMPLOYEE.email.ilike(pattern)) |
            (EMPLOYEE.emp_desk_no.ilike(pattern))
        )
        
    if department_id:
        query = query.filter(EMPLOYEE_WORKSPACE.dept_id == department_id)
        
    if sort_by == "joining_date":
        order_col = EMPLOYEE_WORKSPACE.joining_date
    elif sort_by == "emp_name":
        order_col = EMPLOYEE.emp_name
    elif sort_by == "salary":
        order_col = EMPLOYEE_WORKSPACE.salary
    else:
        order_col = EMPLOYEE.createdAt
        
    if sort_order.lower() == "desc":
        query = query.order_by(order_col.desc())
    else:
        query = query.order_by(order_col.asc())
        
    total = query.count()
    offset = (page - 1) * limit
    find_data = query.offset(offset).limit(limit).all()
    
    result = []
    for emp, info, workspace in find_data:
        result.append({
            "emp_id": emp.emp_id,
            "emp_name": emp.emp_name,
            "email": emp.email,
            "branch_no": workspace.branch_no,
            "dept_id": workspace.dept_id,
            "emp_desk_no": emp.emp_desk_no,
            "gender": info.gender,
            "age": info.age,
            "address": info.address,
            "city": info.city,
            "state": info.state,
            "contact_no": info.contact_no,
            "profile_picture": info.profile_picture,
            "documents": info.documents,
            "joining_date": str(workspace.joining_date.date()) if workspace.joining_date else "",
            "hire_date": str(workspace.hire_date.date()) if workspace.hire_date else "",
            "experience": workspace.experience,
            "salary": workspace.salary,
            "designation": workspace.designation
        })
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit if limit else 1,
        "data": result
    }

@employee_api.get("/display_specific_employee_data")
def display_specific_employee_data(emp_id: str, token: str = Header(...)):
    try:
        verify_token(token)
    except Exception:
        verify_employee_token(token)
        
    find_data = db.query(EMPLOYEE, EMPLOYEE_INFO, EMPLOYEE_WORKSPACE)\
        .join(EMPLOYEE_INFO, EMPLOYEE.emp_id == EMPLOYEE_INFO.emp_id)\
        .join(EMPLOYEE_WORKSPACE, EMPLOYEE.emp_id == EMPLOYEE_WORKSPACE.emp_id)\
        .filter(EMPLOYEE.emp_id == emp_id, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False)\
        .first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Employee Record Not Found")
    
    emp, info, workspace = find_data
    return {
        "emp_id": emp.emp_id,
        "emp_name": emp.emp_name,
        "email": emp.email,
        "branch_no": workspace.branch_no,
        "dept_id": workspace.dept_id,
        "emp_desk_no": emp.emp_desk_no,
        "gender": info.gender,
        "age": info.age,
        "address": info.address,
        "city": info.city,
        "state": info.state,
        "contact_no": info.contact_no,
        "profile_picture": info.profile_picture,
        "documents": info.documents,
        "joining_date": str(workspace.joining_date.date()) if workspace.joining_date else "",
        "hire_date": str(workspace.hire_date.date()) if workspace.hire_date else "",
        "experience": workspace.experience,
        "salary": workspace.salary,
        "designation": workspace.designation
    }

@employee_api.patch("/update_employee_data")
def update_employee_data(emp_id: str, details: PatchEmployeeDataSchema, token: str = Header(...)):
    verify_token(token)
    
    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.emp_id == emp_id, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Employee Record Not Found")
        
    info_data = db.query(EMPLOYEE_INFO).filter(EMPLOYEE_INFO.emp_id == emp_id).first()
    workspace_data = db.query(EMPLOYEE_WORKSPACE).filter(EMPLOYEE_WORKSPACE.emp_id == emp_id).first()
    if not info_data or not workspace_data:
        raise HTTPException(status_code=400, detail="Employee Personal Info or Workspace Info Not Found")
        
    data_without_none = details.model_dump(exclude_none=True)
    email_updated = False
    
    for key, value in data_without_none.items():
        if key == "emp_name":
            check_employee_name(value)
            find_data.emp_name = value
        elif key == "email":
            if value != find_data.email:
                check_email(value)
                find_data.email = value
                email_updated = True
        elif key == "branch_no":
            check_branch_number(value)
            workspace_data.branch_no = value
        elif key == "dept_id":
            workspace_data.dept_id = value
        elif key == "emp_desk_no":
            if value != find_data.emp_desk_no:
                check_employee_desk_number(value)
                find_data.emp_desk_no = value
        elif key == "gender":
            check_gender(value.upper())
            info_data.gender = value.upper()
        elif key == "age":
            check_age_criteria(value)
            info_data.age = value
        elif key == "address":
            info_data.address = value.upper()
        elif key == "city":
            info_data.city = value.upper()
        elif key == "state":
            info_data.state = value.upper()
        elif key == "contact_no":
            check_phone_pattern(value)
            info_data.contact_no = value
        elif key == "hire_date":
            new_hire = check_hire_date(value)
            if workspace_data.joining_date and new_hire > workspace_data.joining_date:
                raise HTTPException(status_code=400, detail="Joining Date Should not be lesser than Hire Date")
            workspace_data.hire_date = new_hire
        elif key == "joining_date":
            new_joining = check_joining_date(value, workspace_data.hire_date)
            workspace_data.joining_date = new_joining
        elif key == "experience":
            check_experience(value)
            workspace_data.experience = value
        elif key == "salary":
            check_salary(value)
            workspace_data.salary = value
        elif key == "designation":
            check_designation(value)
            workspace_data.designation = value
            
    if email_updated:
        find_data.isVerified = False
        
    db.commit()
    db.refresh(find_data)
    db.refresh(info_data)
    db.refresh(workspace_data)
    
    return {
        "Notice": "If Email is Changed Again Verify The Email" if email_updated else "None",
        "Message": "Employee Data Updated Successfully"
    }

@employee_api.delete("/delete_employee_data")
def delete_employee_data(emp_id: str, token: str = Header(...)):
    verify_token(token)
    
    find_data = db.query(EMPLOYEE).filter(EMPLOYEE.emp_id == emp_id, EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False).first()
    if not find_data:
        already_deleted = db.query(EMPLOYEE).filter(EMPLOYEE.emp_id == emp_id, EMPLOYEE.isActive == False, EMPLOYEE.isVerified == False, EMPLOYEE.isDeleted == True).first()
        if already_deleted:
            raise HTTPException(status_code=400, detail="Employee Already Deleted")
        else:
            raise HTTPException(status_code=400, detail="Employee Record Not Found")
            
    find_data.isActive = False
    find_data.isVerified = False
    find_data.isDeleted = True
    
    info_data = db.query(EMPLOYEE_INFO).filter(EMPLOYEE_INFO.emp_id == emp_id).first()
    if info_data:
        db.delete(info_data)
    workspace_data = db.query(EMPLOYEE_WORKSPACE).filter(EMPLOYEE_WORKSPACE.emp_id == emp_id).first()
    if workspace_data:
        db.delete(workspace_data)
        
    db.commit()
    return "Employee Data Deleted"

# ----------------- LEAVE MANAGEMENT (EMPLOYEE) -----------------

@employee_api.post("/apply_leave")
def apply_leave(leave_data: ApplyLeaveSchema, token: str = Header(...)):
    emp_payload = verify_employee_token(token)
    emp_id = emp_payload.get("id")
    
    start_d, end_d = check_leave_dates(leave_data.start_date, leave_data.end_date)
    
    new_leave = LEAVE(
        leave_id = str(uuid.uuid4()),
        emp_id = emp_id,
        leave_type = leave_data.leave_type.upper(),
        start_date = start_d,
        end_date = end_d,
        reason = leave_data.reason,
        status = "PENDING"
    )
    
    db.add(new_leave)
    db.commit()
    db.refresh(new_leave)
    return {"Message": "Leave Applied Successfully", "Data": {
        "leave_id": new_leave.leave_id,
        "status": new_leave.status,
        "start_date": str(new_leave.start_date.date()),
        "end_date": str(new_leave.end_date.date())
    }}

@employee_api.get("/my_leaves")
def my_leaves(token: str = Header(...)):
    emp_payload = verify_employee_token(token)
    emp_id = emp_payload.get("id")
    
    leaves = db.query(LEAVE).filter(LEAVE.emp_id == emp_id).order_by(LEAVE.createdAt.desc()).all()
    res = []
    for l in leaves:
        res.append({
            "leave_id": l.leave_id,
            "emp_id": l.emp_id,
            "leave_type": l.leave_type,
            "start_date": str(l.start_date.date()),
            "end_date": str(l.end_date.date()),
            "reason": l.reason,
            "status": l.status,
            "approved_by": l.approved_by,
            "createdAt": str(l.createdAt)
        })
    return res