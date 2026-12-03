"""Independent Decimal reference implementation for the static golden test corpus."""
from decimal import Decimal,ROUND_HALF_UP

def nearest(value,unit=1):
 return int((Decimal(value)/Decimal(unit)).quantize(Decimal("1"),rounding=ROUND_HALF_UP)*unit)

def reference_tax(facts,fy,regime):
 if regime=="old":
  if facts["age"]>=80: slabs=[(500000,0),(1000000,2000),(None,3000)]
  elif facts["age"]>=60: slabs=[(300000,0),(500000,500),(1000000,2000),(None,3000)]
  else: slabs=[(250000,0),(500000,500),(1000000,2000),(None,3000)]
  standard=min(facts["annual_salary"],50000)
  salary=facts.get("basic_salary") or 0
  hra=0
  if facts.get("hra_received") and facts.get("rent_paid"):
   hra=min(facts["hra_received"],max(0,facts["rent_paid"]-salary//10),salary*(50 if facts["metro_city"] else 40)//100)
  self_cap=50000 if facts["age"]>=60 or facts.get("self_family_senior_citizen") else 25000
  parent_cap=50000 if facts.get("parents_senior_citizens") else 25000
  deductions=min(facts.get("section_80c",0),150000)+min(facts.get("section_80ccd_1b",0),50000)
  deductions+=min(facts.get("section_80d_self_family",0),self_cap)+min(facts.get("section_80d_parents",0),parent_cap)
  deductions+=min(facts.get("home_loan_interest_self_occupied",0),200000)
  rebate_limit,rebate_max=500000,12500
 else:
  slabs=([(300000,0),(700000,500),(1000000,1000),(1200000,1500),(1500000,2000),(None,3000)] if fy=="2024-25" else [(400000,0),(800000,500),(1200000,1000),(1600000,1500),(2000000,2000),(2400000,2500),(None,3000)])
  standard=min(facts["annual_salary"],75000)
  hra=0;deductions=0
  rebate_limit,rebate_max=(700000,25000) if fy=="2024-25" else (1200000,60000)
 taxable=nearest(max(0,facts["annual_salary"]-standard-hra-deductions),10)
 remaining=taxable;lower=0;exact=Decimal(0)
 for upper,rate in slabs:
  ceiling=upper if upper is not None else remaining+lower
  band=max(0,min(taxable,ceiling)-lower)
  exact += Decimal(band)*Decimal(rate)/Decimal(10000)
  if upper is None or taxable<=upper: break
  lower=upper
 base=nearest(exact,1)
 rebate=0
 if facts.get("resident_individual",True):
  if taxable<=rebate_limit: rebate=min(base,rebate_max)
  elif regime=="new": rebate=min(base,rebate_max,max(0,base-(taxable-rebate_limit)))
 after=max(0,base-rebate)
 cess=nearest(Decimal(after)*Decimal(4)/Decimal(100),1)
 return nearest(after+cess,10)
