from fastapi import APIRouter,HTTPException,Header
from database.database import SessionLocal
from src.schema.department import CreateNewDepartmentSchema,SearchDepartment,PatchDepartmentSchema
from src.utils.admin import verify_token
from src.models.admin import DEPT
from src.utils.department import find_same_branch_location,find_same_branch_name,find_same_branch_number,find_same_department_name
import uuid

department_api = APIRouter()

@department_api.post("/create_new_department")
def create_new_department(department:CreateNewDepartmentSchema,token:str = Header(...)):
    admin_info = verify_token(token)
    admin_id = admin_info.get("id")

    find_same_branch_number(department.branch_no)
    # find_same_branch_name(department.branch)
    # find_same_branch_location(department.branch_location)
    department_id = find_same_department_name(department.dept_name, department.branch_location)

    db = SessionLocal()
    try:
        new_department = DEPT(
            dept_id = department_id,
            admin_id = admin_id,
            branch_no = department.branch_no,
            dept_name = department.dept_name.upper(),
            branch = department.branch.upper(),
            branch_location = department.branch_location.upper()
        )
        db.add(new_department)
        db.commit()
        db.refresh(new_department)
        return "New Department Added Successfully"
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

@department_api.get("/search_all_department",response_model=list[SearchDepartment])
def search_all_department(token:str = Header(...)):
    admin_info = verify_token(token)
    db = SessionLocal()
    try:
        find_data = db.query(DEPT).all()
        if not find_data:
            raise HTTPException(status_code=400,detail="No Department Found")
        return find_data
    finally:
        db.close()

@department_api.get("/search_department",response_model=list[SearchDepartment])
def search_department(search_id:str,token:str = Header(...)):
    admin_info = verify_token(token)
    db = SessionLocal()
    try:
        find_data = db.query(DEPT).filter(DEPT.dept_id == search_id).all()
        if not find_data:
            raise HTTPException(status_code=400,detail="No Department Found")
        return find_data
    finally:
        db.close()

@department_api.patch("/update_department")
def update_department(branch_no:str,info:PatchDepartmentSchema,token:str=Header(...)):
    admin_info = verify_token(token)
    admin_id = admin_info.get("id")

    db = SessionLocal()
    try:
        find_data = db.query(DEPT).filter(DEPT.branch_no == branch_no).first()
        if not find_data:
            raise HTTPException(status_code=400,detail="No Branch Found")
        
        data_without_none = info.model_dump(exclude_none = True)
        for key,value in data_without_none.items():
            if key == "dept_name":
                # Use updated branch_location if provided, otherwise use existing
                effective_location = data_without_none.get("branch_location", find_data.branch_location)
                new_dept_id = find_same_department_name(value, effective_location)
                setattr(find_data,key,value)
                setattr(find_data,"dept_id",new_dept_id)
            elif key == "branch_no":
                find_same_branch_number(value)
                setattr(find_data,key,value)
            elif key == "branch":
                find_same_branch_name(value)
                setattr(find_data,key,value)
            elif key == "branch_location":
                find_same_branch_location(value)
                setattr(find_data,key,value)
        find_data.admin_id = admin_id
        db.commit()
        db.refresh(find_data)
        return {"Message":"Updated Successfully","New_Data":find_data}
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

@department_api.delete("/delete_department")
def delete_department(branch_no:str,token:str = Header(...)):
    admin_info = verify_token(token)
    db = SessionLocal()
    try:
        find_data = db.query(DEPT).filter(DEPT.branch_no == branch_no).first()
        if not find_data:
            raise HTTPException(status_code=400,detail="Branch Not Found")
        db.delete(find_data)
        db.commit()
        return "Branch Deleted Successfully"
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# ----------------- DEPARTMENT EMPLOYEES -----------------

from src.models.employee import EMPLOYEE, EMPLOYEE_INFO, EMPLOYEE_WORKSPACE
from src.utils.employee import verify_employee_token
from typing import Optional
from fastapi import Query

@department_api.get("/department/{id}/employees")
def get_department_employees(
    id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    token: str = Header(...)
):
    try:
        verify_token(token)
    except Exception:
        verify_employee_token(token)

    db = SessionLocal()
    try:
        dept = db.query(DEPT).filter((DEPT.dept_id == id) | (DEPT.branch_no == id)).first()
        if not dept:
            raise HTTPException(status_code=400, detail="Department Not Found")
            
        query = db.query(EMPLOYEE, EMPLOYEE_INFO, EMPLOYEE_WORKSPACE)\
            .join(EMPLOYEE_INFO, EMPLOYEE.emp_id == EMPLOYEE_INFO.emp_id)\
            .join(EMPLOYEE_WORKSPACE, EMPLOYEE.emp_id == EMPLOYEE_WORKSPACE.emp_id)\
            .filter(
                (EMPLOYEE_WORKSPACE.dept_id == dept.dept_id) | (EMPLOYEE_WORKSPACE.branch_no == dept.branch_no),
                EMPLOYEE.isActive == True, EMPLOYEE.isVerified == True, EMPLOYEE.isDeleted == False
            )
            
        if search:
            pattern = f"%{search}%"
            query = query.filter((EMPLOYEE.emp_name.ilike(pattern)) | (EMPLOYEE.email.ilike(pattern)))
            
        total = query.count()
        offset = (page - 1) * limit
        results = query.offset(offset).limit(limit).all()
        
        employees = []
        for emp, info, workspace in results:
            employees.append({
                "emp_id": emp.emp_id,
                "emp_name": emp.emp_name,
                "email": emp.email,
                "branch_no": emp.branch_no,
                "dept_id": workspace.dept_id,
                "emp_desk_no": emp.emp_desk_no,
                "gender": info.gender,
                "age": info.age,
                "contact_no": info.contact_no,
                "designation": workspace.designation,
                "salary": workspace.salary,
                "joining_date": str(workspace.joining_date.date()) if workspace.joining_date else ""
            })
            
        return {
            "department": {
                "dept_id": dept.dept_id,
                "dept_name": dept.dept_name,
                "branch_no": dept.branch_no,
                "branch": dept.branch,
                "branch_location": dept.branch_location
            },
            "total_employees": total,
            "page": page,
            "limit": limit,
            "employees": employees
        }
    finally:
        db.close()