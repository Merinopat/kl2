import pint
u = pint.UnitRegistry(auto_reduce_dimensions = True, system='mks')
#from __future__ import annotations
Q = u.Quantity

# Silence NEP 18 warning
import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    Q([])