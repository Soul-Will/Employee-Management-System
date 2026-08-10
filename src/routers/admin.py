from fastapi import APIRouter, HTTPException, Depends, Header, Query
from sqlalchemy import or_
from database.database import SessionLocal
from src.schema.admin import RegisterNewAdmin, SearchAdmin, PatchAdminDetails, ForgetAdminPassword, DashboardStatsSchema
from src.schema.employee import ApproveLeaveSchema
from src.models.admin import ADMIN, OTP, DEPT
from src.models.employee import EMPLOYEE, EMPLOYEE_WORKSPACE, LEAVE
import uuid
from datetime import datetime
from typing import Optional
from src.utils.admin import pwd_content, decode_token, find_same_email, find_same_username, username_validation, password_validation, generate_otp, send_email, passchecker, get_token, verify_token

admin_routers = APIRouter()
db = SessionLocal()

@admin_routers.post("/register_new_admin")
def register_new_admin(admin: RegisterNewAdmin):
    find_data = db.query(ADMIN).first()
    if find_data:
        find_same_email(admin.email)
        find_same_username(admin.name)
    username_validation(admin.name)
    password_validation(admin.password)
    new_admin = ADMIN(
        admin_id = str(uuid.uuid4()),
        name = admin.name,
        email = admin.email,
        password = pwd_content.hash(admin.password)
    )
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return "Registration Successful"

@admin_routers.post("/generate_otp")
def generatee_otp(email: str):
    find_data = db.query(ADMIN).filter(email == ADMIN.email, ADMIN.isActive == True, ADMIN.isVerified == False, ADMIN.isDeleted == False).first()
    if db.query(ADMIN).filter(email == ADMIN.email, ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False).first():
        raise HTTPException(status_code=400, detail="Email Already Verified")
    if not find_data:
        raise HTTPException(status_code=400, detail="Email Not Found")
    
    generated_otp = generate_otp()

    new_otp = OTP(
        otp_id = str(uuid.uuid4()),
        verification_id = find_data.admin_id,
        email = find_data.email,
        otp = str(generated_otp)
    )

    send_email(find_data.email, "Admin Email Verification OTP", f"Generated OTP for Verification is {generated_otp}")

    db.add(new_otp)
    db.commit()
    db.refresh(new_otp)
    return "OTP Generated Successfully"

@admin_routers.delete("/verify_otp")
def verify_otp(email: str, otp: str):
    find_data = db.query(ADMIN).filter(email == ADMIN.email, ADMIN.isActive == True, ADMIN.isVerified == False, ADMIN.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Admin Not Found")
    find_otp = db.query(OTP).filter(email == OTP.email, otp == OTP.otp).first()
    if not find_otp:
        raise HTTPException(status_code=400, detail="OTP doesn't Match")
    find_data.isVerified = True
    db.delete(find_otp)
    db.commit()
    db.refresh(find_data)
    return "Email Verification Done Successfully"

@admin_routers.get("/login")
def login(name: str, password: str):
    find_data = db.query(ADMIN).filter(or_(ADMIN.name == name, ADMIN.email == name), ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False).first()
    if db.query(ADMIN).filter(or_(ADMIN.name == name, ADMIN.email == name), ADMIN.isActive == True, ADMIN.isVerified == False, ADMIN.isDeleted == False).first():
        raise HTTPException(status_code=400, detail="Email Verification Pending")
    if not find_data:
        raise HTTPException(status_code=400, detail="User Not Found")
    passchecker(password, find_data.password)
    access_token = get_token(find_data.admin_id, find_data.name, find_data.email, role="admin")
    return {"Access Token": access_token}

# ----------------- DASHBOARD / ANALYTICS APIS -----------------

@admin_routers.get("/admin/dashboard_stats", response_model=DashboardStatsSchema)
@admin_routers.get("/dashboard_stats", response_model=DashboardStatsSchema)
def dashboard_stats(token: str = Header(...)):
    verify_token(token)
    
    total_admins = db.query(ADMIN).filter(ADMIN.isActive == True, ADMIN.isDeleted == False).count()
    total_departments = db.query(DEPT).count()
    total_active_employees = db.query(EMPLOYEE).filter(EMPLOYEE.isActive == True, EMPLOYEE.isDeleted == False).count()
    total_inactive_employees = db.query(EMPLOYEE).filter((EMPLOYEE.isActive == False) | (EMPLOYEE.isDeleted == True)).count()
    
    now = datetime.now()
    first_day_of_month = datetime(now.year, now.month, 1)
    new_hires_this_month = db.query(EMPLOYEE_WORKSPACE).filter(EMPLOYEE_WORKSPACE.joining_date >= first_day_of_month).count()
    
    return {
        "total_admins": total_admins,
        "total_departments": total_departments,
        "total_active_employees": total_active_employees,
        "total_inactive_employees": total_inactive_employees,
        "new_hires_this_month": new_hires_this_month
    }

# ----------------- PAGINATION, FILTERING & SEARCH -----------------

@admin_routers.get("/search_all_admin")
def search_all_admin(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("createdAt"),
    sort_order: Optional[str] = Query("asc"),
    token: str = Header(...)
):
    verify_token(token)
    query = db.query(ADMIN).filter(ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False)
    
    if search:
        pattern = f"%{search}%"
        query = query.filter((ADMIN.name.ilike(pattern)) | (ADMIN.email.ilike(pattern)))
        
    if sort_by == "name":
        order_col = ADMIN.name
    elif sort_by == "email":
        order_col = ADMIN.email
    else:
        order_col = ADMIN.createdAt
        
    if sort_order.lower() == "desc":
        query = query.order_by(order_col.desc())
    else:
        query = query.order_by(order_col.asc())
        
    total = query.count()
    offset = (page - 1) * limit
    admins = query.offset(offset).limit(limit).all()
    
    data = [{"admin_id": a.admin_id, "name": a.name, "email": a.email} for a in admins]
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit if limit else 1,
        "data": data
    }

@admin_routers.get("/search_admin", response_model=SearchAdmin)
def search_admin(search_id: str, token: str = Header(...)):
    verify_token(token)
    find_data = db.query(ADMIN).filter(search_id == ADMIN.admin_id, ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="No Data Found")
    return find_data

@admin_routers.patch("/update_admin")
def update_admin(admin: PatchAdminDetails, token: str = Header(...)):
    info_payload = verify_token(token)
    update_id = info_payload.get("id")
    find_data = db.query(ADMIN).filter(update_id == ADMIN.admin_id, ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False).first()
    
    data_without_none = admin.model_dump(exclude_none=True)

    for key, value in data_without_none.items():
        if key == "password":
            setattr(find_data, key, pwd_content.hash(value))
        elif key == "name":
            find_same_username(value)
            setattr(find_data, key, value)
        elif key == "email":
            find_same_email(value)
            setattr(find_data, key, value)
            find_data.isVerified = False

    db.commit()
    db.refresh(find_data)
    return {"Notice": "If Email is Changed Again Verify The Email", "Message": "Admin Data Updated Successfully", "Data": find_data}

@admin_routers.get("/delete_admin")
def delete_admin(token: str = Header(...)):
    info_payload = verify_token(token)
    delete_id = info_payload.get("id")
    find_data = db.query(ADMIN).filter(ADMIN.admin_id == delete_id, ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False).first()
    if db.query(ADMIN).filter(ADMIN.admin_id == delete_id, ADMIN.isActive == False, ADMIN.isVerified == False, ADMIN.isDeleted == True).first():
        raise HTTPException(status_code=400, detail="Admin Already Deleted")
    find_data.isActive = False
    find_data.isVerified = False
    find_data.isDeleted = True
    db.commit()
    db.refresh(find_data)
    return "Admin Data Deleted"

@admin_routers.post("/forget_password_and_generate_otp")
def forget_password_and_generate_otp(email: str):
    find_data = db.query(ADMIN).filter(ADMIN.email == email, ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Email Not Found")
    generated_otp = generate_otp()
    send_email(find_data.email, "Verification OTP for Forget Password", f"Verification OTP for Forget Password {generated_otp}")
    new_otp = OTP(
        otp_id = str(uuid.uuid4()),
        verification_id = find_data.admin_id,
        email = find_data.email,
        otp = str(generated_otp)
    )
    db.add(new_otp)
    db.commit()
    db.refresh(new_otp)
    return "OTP Generated Successfully For Forget Password"

def forget_password_and_verfiy_otp(email: str, otp: str):
    find_data = db.query(ADMIN).filter(ADMIN.email == email, ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Email Not Found")
    otp_data = db.query(OTP).filter(otp == OTP.otp, email == OTP.email).first()
    if not otp_data:
        raise HTTPException(status_code=400, detail="OTP Doesn't Match")
    db.delete(otp_data)
    db.commit()
    return find_data.email

@admin_routers.put("/forget_password_set_new_password")
def forget_password_set_new_password(new_password: ForgetAdminPassword, email: str = Depends(forget_password_and_verfiy_otp)):
    find_data = db.query(ADMIN).filter(ADMIN.email == email, ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False).first()
    if not find_data:
        raise HTTPException(status_code=400, detail="Admin Not Found")
    if new_password.password != new_password.confirm_password:
        raise HTTPException(status_code=400, detail="New Password And Confirm Password Are Not Same")
    find_data.password = pwd_content.hash(new_password.confirm_password)
    db.commit()
    db.refresh(find_data)
    return "Password Changed Successfully"

@admin_routers.get("/reset_password")
def reset_password(changePassword: ForgetAdminPassword, token: str = Header(...)):
    admin_info = verify_token(token)
    admin_id = admin_info.get("id")
    find_data = db.query(ADMIN).filter(ADMIN.admin_id == admin_id, ADMIN.isActive == True, ADMIN.isVerified == True, ADMIN.isDeleted == False).first()
    if changePassword.password != changePassword.confirm_password:
        raise HTTPException(status_code=400, detail="New Password And Confirm Password Are Not Same")
    passchecker(changePassword.confirm_password, find_data.password)
    find_data.password = pwd_content.hash(changePassword.confirm_password)
    db.commit()
    db.refresh(find_data)
    return "Password Changed Successfully"

# ----------------- LEAVE APPROVALS (ADMIN) -----------------

@admin_routers.get("/admin/all_leaves")
@admin_routers.get("/all_leaves")
def all_leaves(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
    token: str = Header(...)
):
    verify_token(token)
    query = db.query(LEAVE)
    if status:
        query = query.filter(LEAVE.status == status.upper())
    
    query = query.order_by(LEAVE.createdAt.desc())
    total = query.count()
    offset = (page - 1) * limit
    leaves = query.offset(offset).limit(limit).all()
    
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
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit if limit else 1,
        "data": res
    }

@admin_routers.patch("/admin/approve_leave/{leave_id}")
@admin_routers.patch("/approve_leave/{leave_id}")
def approve_leave(leave_id: str, action: ApproveLeaveSchema, token: str = Header(...)):
    admin_info = verify_token(token)
    admin_id = admin_info.get("id")
    
    leave_rec = db.query(LEAVE).filter(LEAVE.leave_id == leave_id).first()
    if not leave_rec:
        raise HTTPException(status_code=400, detail="Leave Request Not Found")
        
    status_upper = action.status.upper()
    if status_upper not in ["APPROVED", "REJECTED", "PENDING"]:
        raise HTTPException(status_code=400, detail="Invalid Status. Choose APPROVED, REJECTED, or PENDING.")
        
    leave_rec.status = status_upper
    leave_rec.approved_by = admin_id
    db.commit()
    db.refresh(leave_rec)
    return {"Message": f"Leave status updated to {status_upper}", "leave_id": leave_rec.leave_id, "status": leave_rec.status}