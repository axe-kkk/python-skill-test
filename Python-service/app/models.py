"""Pydantic model for the student payload returned by the Node.js API.

Validates and normalizes the upstream JSON so the PDF layer works with a typed,
predictable object instead of a loose dict. Field names are snake_case Python
attributes; `alias` maps them to the camelCase JSON keys the API actually returns
(`class` is aliased because it is a Python keyword).
"""

from typing import Optional, Union

from pydantic import BaseModel, ConfigDict, Field


class Student(BaseModel):
    # populate_by_name -> accept either the alias (JSON) or the field name;
    # extra="ignore" -> tolerate additional keys the API may add later.
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    id: Optional[int] = None
    name: Optional[str] = None
    email: Optional[str] = None
    system_access: Optional[bool] = Field(default=None, alias="systemAccess")
    phone: Optional[str] = None
    gender: Optional[str] = None
    dob: Optional[str] = None
    class_name: Optional[str] = Field(default=None, alias="class")
    section: Optional[str] = None
    roll: Optional[Union[int, str]] = None
    father_name: Optional[str] = Field(default=None, alias="fatherName")
    father_phone: Optional[str] = Field(default=None, alias="fatherPhone")
    mother_name: Optional[str] = Field(default=None, alias="motherName")
    mother_phone: Optional[str] = Field(default=None, alias="motherPhone")
    guardian_name: Optional[str] = Field(default=None, alias="guardianName")
    guardian_phone: Optional[str] = Field(default=None, alias="guardianPhone")
    relation_of_guardian: Optional[str] = Field(default=None, alias="relationOfGuardian")
    current_address: Optional[str] = Field(default=None, alias="currentAddress")
    permanent_address: Optional[str] = Field(default=None, alias="permanentAddress")
    admission_date: Optional[str] = Field(default=None, alias="admissionDate")
    reporter_name: Optional[str] = Field(default=None, alias="reporterName")
