from pydantic import BaseModel,EmailStr
from typing import Optional

class RegisterNewAdmin(BaseModel):
    name : str
    email : EmailStr
    password :str

class SearchAdmin(BaseModel):
    admin_id : str
    name : str
    email : str

class PatchAdminDetails(BaseModel):
    name : Optional[str] = None
    email : Optional[EmailStr] = None
    password : Optional[str] = None

class ForgetAdminPassword(BaseModel):
    password : str
    confirm_password : str

class DashboardStatsSchema(BaseModel):
    total_admins : int
    total_departments : int
    total_active_employees : int
    total_inactive_employees : int
    new_hires_this_month : int