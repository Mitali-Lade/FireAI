"""Versioned statutory parameters. Review against primary legislation before use."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Slab:
    upper: int | None
    rate: int  # basis points: 500 = 5%
@dataclass(frozen=True)
class TaxYearRules:
    fy: str
    old_slabs_general: tuple[Slab,...]
    old_slabs_senior: tuple[Slab,...]
    old_slabs_super_senior: tuple[Slab,...]
    new_slabs: tuple[Slab,...]
    standard_old: int
    standard_new: int
    rebate_old_limit: int
    rebate_old_max: int
    rebate_new_limit: int
    rebate_new_max: int
    surcharge_thresholds: tuple[tuple[int,int],...]
    max_surcharge_new: int = 2500
    cess_bp: int = 400

FY_2024_25 = TaxYearRules(
 "2024-25",
 (Slab(250000,0),Slab(500000,500),Slab(1000000,2000),Slab(None,3000)),
 (Slab(300000,0),Slab(500000,500),Slab(1000000,2000),Slab(None,3000)),
 (Slab(500000,0),Slab(1000000,2000),Slab(None,3000)),
 (Slab(300000,0),Slab(700000,500),Slab(1000000,1000),Slab(1200000,1500),Slab(1500000,2000),Slab(None,3000)),
 50000,75000,500000,12500,700000,25000,
 ((5000000,1000),(10000000,1500),(20000000,2500),(50000000,3700)))
FY_2025_26 = TaxYearRules(
 "2025-26", FY_2024_25.old_slabs_general, FY_2024_25.old_slabs_senior,
 FY_2024_25.old_slabs_super_senior,
 (Slab(400000,0),Slab(800000,500),Slab(1200000,1000),Slab(1600000,1500),Slab(2000000,2000),Slab(2400000,2500),Slab(None,3000)),
 50000,75000,500000,12500,1200000,60000,
 ((5000000,1000),(10000000,1500),(20000000,2500),(50000000,2500)))
RULESETS={r.fy:r for r in (FY_2024_25,FY_2025_26)}
