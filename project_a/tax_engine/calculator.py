from dataclasses import asdict
from decimal import Decimal
from .models import TaxInput
from .rules import RULESETS, TaxYearRules

def slab_lines(income:int,slabs)->tuple[list[dict],int]:
    income=max(0,int(income)); total_bp=0; lower=0; lines=[]
    for s in slabs:
        upper=s.upper if s.upper is not None else income
        taxable=max(0,min(income,upper)-lower)
        numerator=taxable*s.rate; total_bp += numerator
        if taxable:
            lines.append({"lower_exclusive":lower,"upper_inclusive":s.upper,
              "taxable_amount":taxable,"rate_basis_points":s.rate,
              "tax_exact_rupees":str(Decimal(numerator)/Decimal(10000))})
        if s.upper is None or income<=s.upper: break
        lower=s.upper
    # Round aggregate tax to nearest rupee, half up (avoid rounding each slab separately).
    return lines,(total_bp+5000)//10000

def slab_tax(income:int,slabs)->int:
    return slab_lines(income,slabs)[1]

def round_nearest_10(amount:int)->int:
    """Income-tax Act sections 288A/288B: round total income/tax payable to nearest 10."""
    return ((int(amount)+5)//10)*10

def hra_exemption(x:TaxInput)->int:
    if not x.hra_received or not x.rent_paid: return 0
    salary=(x.basic_salary or 0)+x.da_included_for_hra
    city_limit=(salary*50)//100 if x.metro_city else (salary*40)//100
    rent_less_10=max(0,x.rent_paid-salary//10)
    return min(x.hra_received,city_limit,rent_less_10)

def _slabs(x,r,regime):
    if regime=="new": return r.new_slabs
    if x.age is None: raise ValueError("Age is required to calculate the old regime accurately")
    if x.age>=80: return r.old_slabs_super_senior
    if x.age>=60: return r.old_slabs_senior
    return r.old_slabs_general

def _surcharge(income:int, tax_after_rebate:int, rules:TaxYearRules, regime:str, slabs)->tuple[int,int]:
    rate=0
    crossed=[]
    for threshold,bp in rules.surcharge_thresholds:
        if income>threshold:
            rate=min(bp,rules.max_surcharge_new) if regime=="new" else bp
            crossed.append((threshold,rate))
    raw=(tax_after_rebate*rate+5000)//10000
    # Marginal relief: tax+surcharge at income is capped at tax+surcharge
    # at the threshold plus the income above that threshold.
    if crossed:
        threshold,current_rate=crossed[-1]
        prior_rate=0
        for t,bp in rules.surcharge_thresholds:
            if t>=threshold: break
            if threshold>t: prior_rate=min(bp,rules.max_surcharge_new) if regime=="new" else bp
        tax_at_threshold=slab_tax(threshold,slabs)
        tax_at_threshold=max(0,tax_at_threshold - (rules.rebate_new_max if regime=="new" and threshold<=rules.rebate_new_limit else 0))
        surcharge_at_threshold=tax_at_threshold*prior_rate//10000
        maximum_total=max(0,tax_at_threshold+surcharge_at_threshold+(income-threshold))
        raw=min(raw,max(0,maximum_total-tax_after_rebate))
    return raw,rate

def calculate(x:TaxInput,regime:str,rules_override:TaxYearRules|None=None)->dict:
    if x.financial_year not in RULESETS: raise ValueError(f"Unsupported FY: {x.financial_year}")
    if regime not in {"old","new"}: raise ValueError("regime must be old or new")
    if regime=="old" and x.age is None: raise ValueError("Age is required to compare the old regime; ask the user rather than assuming")
    r=rules_override or RULESETS[x.financial_year]
    standard=min(x.annual_salary,r.standard_old if regime=="old" else r.standard_new)
    hra=hra_exemption(x) if regime=="old" else 0
    deduction_lines={"80C":0,"80CCD(1B)":0,"80D_self_family":0,"80D_parents":0,"24(b)_self_occupied":0}
    if regime=="old":
        deduction_lines["80C"]=min(x.section_80c,150000)
        deduction_lines["80CCD(1B)"]=min(x.section_80ccd_1b,50000)
        self_cap=50000 if x.self_family_senior_citizen else 25000
        parent_cap=50000 if x.parents_senior_citizens else 25000
        deduction_lines["80D_self_family"]=min(x.section_80d_self_family,self_cap)
        deduction_lines["80D_parents"]=min(x.section_80d_parents,parent_cap)
        deduction_lines["24(b)_self_occupied"]=min(x.home_loan_interest_self_occupied,200000)
    deductions=sum(deduction_lines.values())
    taxable_unrounded=max(0,x.annual_salary-standard-hra-deductions)
    taxable=round_nearest_10(taxable_unrounded)
    slabs=_slabs(x,r,regime)
    slab_detail,base=slab_lines(taxable,slabs)
    limit=r.rebate_old_limit if regime=="old" else r.rebate_new_limit
    max_rebate=r.rebate_old_max if regime=="old" else r.rebate_new_max
    rebate=min(base,max_rebate) if x.resident_individual and taxable<=limit else 0
    # Section 87A marginal relief in the new regime just above the rebate threshold.
    if regime=="new" and x.resident_individual and taxable>limit:
        rebate=min(base,max_rebate,max(0,base-(taxable-limit)))
    after_rebate=max(0,base-rebate)
    surcharge, surcharge_bp=_surcharge(taxable,after_rebate,r,regime,slabs)
    cess=((after_rebate+surcharge)*r.cess_bp+5000)//10000
    tax_before_288b=after_rebate+surcharge+cess
    total=round_nearest_10(tax_before_288b)
    hra_salary=(x.basic_salary or 0)+x.da_included_for_hra
    hra_detail={"hra_received":x.hra_received,"eligible_salary_basic_plus_da":hra_salary,
      "rent_less_10_percent_salary":max(0,x.rent_paid-hra_salary//10),
      "city_salary_limit":(hra_salary*(50 if x.metro_city else 40))//100 if x.metro_city is not None else 0,
      "exemption":hra}
    return {"financial_year":x.financial_year,"regime":regime,"gross_salary":x.annual_salary,
      "standard_deduction":standard,"hra_exemption":hra,"hra_calculation":hra_detail,
      "deduction_breakdown":deduction_lines,"chapter_via_deductions":deductions,
      "taxable_income_before_288a_rounding":taxable_unrounded,"taxable_income":taxable,
      "tax_before_rebate":base,"rebate_87a":rebate,"surcharge":surcharge,
      "surcharge_rate_bp":surcharge_bp,"tax_plus_surcharge_before_cess":after_rebate+surcharge,
      "cess":cess,"tax_before_288b_rounding":tax_before_288b,"total_tax":total,
      "trace":{"rule_version":x.financial_year,"slabs":[asdict(s) for s in slabs],
      "slab_calculation":slab_detail,
      "clauses":["Income-tax Act section 16(ia): standard deduction",
      "Income-tax Act section 10(13A): HRA exemption" if hra else "Section 10(13A): no HRA exemption claimed",
      "Income-tax Act sections 80C, 80CCD(1B), 80D and 24(b)" if deductions else "No Chapter VI-A / section 24(b) deduction claimed",
      "Income-tax Act section 87A: rebate","Finance Act: surcharge and marginal relief",
      "Health and Education Cess: 4%"],
      "source_urls":["https://www.indiabudget.gov.in/budget2024-25/doc/Finance_Bill.pdf",
        "https://www.indiabudget.gov.in/budget2025-26/doc/Finance_Bill.pdf",
        "https://www.incometax.gov.in/iec/foportal/help/individual/return-applicable-3"]}}

def compare(x:TaxInput)->dict:
    old,new=calculate(x,"old"),calculate(x,"new")
    chosen="old" if old["total_tax"]<new["total_tax"] else "new"
    return {"old":old,"new":new,"recommended_regime":chosen,
      "tax_saving":abs(old["total_tax"]-new["total_tax"])}
