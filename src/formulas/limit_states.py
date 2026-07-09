import math

# --- BOLTS ---

def bolt_shear(Fnv_cell: str, Ab_cell: str, n_shear_planes: int = 1) -> str:
    """AISC J3.6: Tensile and Shear Strength of Bolts
    phi = 0.75
    """
    return f"=0.75 * {Fnv_cell} * {Ab_cell} * {n_shear_planes}"

def bolt_bearing(d_cell: str, t_cell: str, Fu_cell: str) -> str:
    """AISC J3.10: Bearing Strength at bolt holes (assuming deformation at hole is a design consideration)
    phi = 0.75
    Rn = 2.4 * d * t * Fu
    """
    return f"=0.75 * 2.4 * {d_cell} * {t_cell} * {Fu_cell}"

def bolt_tearout(lc_cell: str, t_cell: str, Fu_cell: str) -> str:
    """AISC J3.10: Tearout Strength at bolt holes (assuming deformation at hole is a design consideration)
    phi = 0.75
    Rn = 1.2 * lc * t * Fu
    """
    return f"=0.75 * 1.2 * {lc_cell} * {t_cell} * {Fu_cell}"

# --- PLATES AND ELEMENTS ---

def shear_yielding(Agv_cell: str, Fy_cell: str) -> str:
    """AISC J4.2: Shear Yielding
    phi = 1.00
    Rn = 0.60 * Fy * Agv
    """
    return f"=1.00 * 0.60 * {Fy_cell} * {Agv_cell}"

def shear_rupture(Anv_cell: str, Fu_cell: str) -> str:
    """AISC J4.2: Shear Rupture
    phi = 0.75
    Rn = 0.60 * Fu * Anv
    """
    return f"=0.75 * 0.60 * {Fu_cell} * {Anv_cell}"

def block_shear(Agv_cell: str, Anv_cell: str, Ant_cell: str, Fy_cell: str, Fu_cell: str, Ubs: float = 1.0) -> str:
    """AISC J4.3: Block Shear Strength
    phi = 0.75
    Rn = 0.60 * Fu * Anv + Ubs * Fu * Ant <= 0.60 * Fy * Agv + Ubs * Fu * Ant
    """
    term1 = f"(0.60 * {Fu_cell} * {Anv_cell} + {Ubs} * {Fu_cell} * {Ant_cell})"
    term2 = f"(0.60 * {Fy_cell} * {Agv_cell} + {Ubs} * {Fu_cell} * {Ant_cell})"
    return f"=0.75 * MIN({term1}, {term2})"

def tension_yielding(Ag_cell: str, Fy_cell: str) -> str:
    """AISC J4.1: Tension Yielding
    phi = 0.90
    Rn = Fy * Ag
    """
    return f"=0.90 * {Fy_cell} * {Ag_cell}"

def tension_rupture(Ae_cell: str, Fu_cell: str) -> str:
    """AISC J4.1: Tension Rupture
    phi = 0.75
    Rn = Fu * Ae
    """
    return f"=0.75 * {Fu_cell} * {Ae_cell}"

def compression_yielding(Ag_cell: str, Fy_cell: str) -> str:
    return f"=0.90 * {Fy_cell} * {Ag_cell}"

# --- WELDS ---

def fillet_weld_shear(Fexx_cell: str, D_sixteenths_cell: str, length_cell: str, n_welds: int = 1) -> str:
    """AISC J2.4: Fillet Weld Shear Strength
    phi = 0.75
    Rn = 0.60 * Fexx * (sqrt(2)/2) * (D/16) * length
    """
    sqrt2_over_2 = math.sqrt(2)/2
    return f"=0.75 * 0.60 * {Fexx_cell} * {sqrt2_over_2} * ({D_sixteenths_cell}/16) * {length_cell} * {n_welds}"
