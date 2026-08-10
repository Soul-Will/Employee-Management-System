from pydantic import BaseModel
from sqlalchemy import Date
from typing import Optional

class RegisterNewEmployee(BaseModel):
    branch_no : str
    emp_name : str
    emp_desk_no : str
    email : str
    password : Optional[str] = None

class EmployeeLoginSchema(BaseModel):
    email : str
    password : str

class EmployeeForgetPasswordSchema(BaseModel):
    password : str
    confirm_password : str

class AddEmployeePersonalInfo(BaseModel):
    gender : str
    age : str
    address : str
    city : str
    state : str
    contact_no : str

class AddEmployeeWorkspaceInfo(BaseModel):
    emp_id : str
    branch_no : str
    dept_id : Optional[str] = None
    joining_date : str
    hire_date : str
    experience : str
    salary : str
    designation : str

    class Config:
        json_schema_extra = {
            "example" : {
                "emp_id" : "qwertyuiopasdfghjklzxcvbnm",
                "branch_no" : "01",
                "dept_id" : "uuid-department-id",
                "joining_date" : "YYYY-MM-DD",
                "hire_date" : "YYYY-MM-DD",
                "experience" : "5",
                "salary" : "20000",
                "designation" : "Developer"
            }
        }

class DisplayEmployeeData(BaseModel):
    emp_id : str
    emp_name : str
    email : str
    branch_no : str
    dept_id : Optional[str] = None
    emp_desk_no : str
    gender : str
    age : str
    address : str
    city : str
    state : str
    contact_no : str
    profile_picture : Optional[str] = None
    documents : Optional[str] = None
    joining_date : str
    hire_date : str
    experience : str
    salary : str
    designation : str

class PatchEmployeeDataSchema(BaseModel):
    emp_name : Optional[str] = None
    email : Optional[str] = None
    branch_no : Optional[str] = None
    dept_id : Optional[str] = None
    emp_desk_no : Optional[str] = None
    gender : Optional[str] = None
    age : Optional[str] = None
    address : Optional[str] = None
    city : Optional[str] = None
    state : Optional[str] = None
    contact_no : Optional[str] = None
    joining_date : Optional[str] = None
    hire_date : Optional[str] = None
    experience : Optional[str] = None
    salary : Optional[str] = None
    designation : Optional[str] = None

class ApplyLeaveSchema(BaseModel):
    leave_type : str
    start_date : str
    end_date : str
    reason : str

class LeaveResponseSchema(BaseModel):
    leave_id : str
    emp_id : str
    leave_type : str
    start_date : str
    end_date : str
    reason : str
    status : str
    approved_by : Optional[str] = None
    createdAt : str

class ApproveLeaveSchema(BaseModel):
    status : str