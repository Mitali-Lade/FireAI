from pydantic import BaseModel, Field, model_validator

class TaxInput(BaseModel):
    """Salary-only facts. Unknown facts stay None; never infer them."""
    annual_salary: int = Field(ge=0)
    basic_salary: int | None = Field(default=None, ge=0)
    da_included_for_hra: int = Field(default=0, ge=0)
    hra_received: int = Field(default=0, ge=0)
    rent_paid: int = Field(default=0, ge=0)
    metro_city: bool | None = None
    section_80c: int = Field(default=0, ge=0)
    section_80ccd_1b: int = Field(default=0, ge=0)
    section_80d_self_family: int = Field(default=0, ge=0)
    self_family_senior_citizen: bool | None = None
    section_80d_parents: int = Field(default=0, ge=0)
    parents_senior_citizens: bool | None = None
    home_loan_interest_self_occupied: int = Field(default=0, ge=0)
    age: int | None = Field(default=None, ge=18, le=120)
    resident_individual: bool = True
    financial_year: str = "2024-25"

    @model_validator(mode="after")
    def validate_dependencies(self):
        if self.hra_received and self.rent_paid and (self.basic_salary is None or self.metro_city is None):
            raise ValueError("HRA needs basic_salary and metro_city when rent is paid; do not guess")
        if self.section_80d_self_family and (self.age is None or self.age < 60) and self.self_family_senior_citizen is None:
            raise ValueError("Section 80D needs to know whether any insured self/family member is a senior citizen")
        if self.age is not None and self.age >= 60 and self.section_80d_self_family:
            object.__setattr__(self, "self_family_senior_citizen", True)
        if self.section_80d_parents and self.parents_senior_citizens is None:
            raise ValueError("Section 80D for parents needs their senior-citizen status")
        if self.basic_salary is not None and self.basic_salary + self.da_included_for_hra > self.annual_salary:
            raise ValueError("Basic salary plus eligible DA cannot exceed annual salary in this salary-only model")
        return self
