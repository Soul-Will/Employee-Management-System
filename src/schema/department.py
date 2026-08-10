from pydantic import BaseModel
from typing import Optional

class CreateNewDepartmentSchema(BaseModel):
    branch_no : str
    dept_name : str
    branch : str
    branch_location : str

class SearchDepartment(BaseModel):
    dept_id : str
    admin_id :str
    branch_no : str
    dept_name : str
    branch : str
    branch_location : str

class PatchDepartmentSchema(BaseModel):
    branch_no : Optional[str] = None
    dept_name : Optional[str] = None
    branch : Optional[str] = None
    branch_location : Optional[str] = None