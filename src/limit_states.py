import math

# --- BOLTS ---

def bolt_shear(Fnv: float, Ab: float, n_shear_planes: int = 1) -> float:
    """AISC J3.6: Tensile and Shear Strength of Bolts
    phi = 0.75
    """
    Rn = Fnv * Ab * n_shear_planes
    return 0.75 * Rn

def bolt_bearing(d: float, t: float, Fu: float) -> float:
    """AISC J3.10: Bearing Strength at bolt holes (assuming deformation at hole is a design consideration)
    phi = 0.75
    Rn = 2.4 * d * t * Fu
    """
    Rn = 2.4 * d * t * Fu
    return 0.75 * Rn

def bolt_tearout(lc: float, t: float, Fu: float) -> float:
    """AISC J3.10: Tearout Strength at bolt holes (assuming deformation at hole is a design consideration)
    phi = 0.75
    Rn = 1.2 * lc * t * Fu
    """
    Rn = 1.2 * lc * t * Fu
    return 0.75 * Rn

# --- PLATES AND ELEMENTS ---

def shear_yielding(Agv: float, Fy: float) -> float:
    """AISC J4.2: Shear Yielding
    phi = 1.00
    Rn = 0.60 * Fy * Agv
    """
    Rn = 0.60 * Fy * Agv
    return 1.00 * Rn

def shear_rupture(Anv: float, Fu: float) -> float:
    """AISC J4.2: Shear Rupture
    phi = 0.75
    Rn = 0.60 * Fu * Anv
    """
    Rn = 0.60 * Fu * Anv
    return 0.75 * Rn

def block_shear(Agv: float, Anv: float, Ant: float, Fy: float, Fu: float, Ubs: float = 1.0) -> float:
    """AISC J4.3: Block Shear Strength
    phi = 0.75
    Rn = 0.60 * Fu * Anv + Ubs * Fu * Ant <= 0.60 * Fy * Agv + Ubs * Fu * Ant
    """
    term1 = 0.60 * Fu * Anv + Ubs * Fu * Ant
    term2 = 0.60 * Fy * Agv + Ubs * Fu * Ant
    Rn = min(term1, term2)
    return 0.75 * Rn

def tension_yielding(Ag: float, Fy: float) -> float:
    """AISC J4.1: Tension Yielding
    phi = 0.90
    Rn = Fy * Ag
    """
    Rn = Fy * Ag
    return 0.90 * Rn

def tension_rupture(Ae: float, Fu: float) -> float:
    """AISC J4.1: Tension Rupture
    phi = 0.75
    Rn = Fu * Ae
    """
    Rn = Fu * Ae
    return 0.75 * Rn

def compression_yielding(Ag: float, Fy: float, K: float = 1.0, L: float = 0.0, r: float = 1.0) -> float:
    """Simplified Compression (yielding or buckling)
    For short plates, assume KL/r is very small so Fcr ~ Fy.
    """
    # Assuming short element, limit state is yielding
    Rn = Fy * Ag
    return 0.90 * Rn

# --- WELDS ---

def fillet_weld_shear(Fexx: float, D_sixteenths: float, length: float) -> float:
    """AISC J2.4: Fillet Weld Shear Strength
    phi = 0.75
    Rn = 0.60 * Fexx * (sqrt(2)/2) * (D/16) * length
    where D is number of sixteenths of an inch (e.g. 4 for 1/4" weld).
    """
    a = (D_sixteenths / 16.0) * (math.sqrt(2) / 2.0)
    Rn = 0.60 * Fexx * a * length
    return 0.75 * Rn
