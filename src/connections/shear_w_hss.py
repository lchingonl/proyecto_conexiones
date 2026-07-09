import math
from src.materials import SteelMaterial, BoltMaterial, WeldMaterial
from src.profiles import WShape, HSSShape
from src.limit_states import *

def check_shear_bolted_w_hss(
    beam: WShape, col: HSSShape, 
    beam_mat: SteelMaterial, col_mat: SteelMaterial, 
    plate_mat: SteelMaterial, bolt_mat: BoltMaterial, weld_mat: WeldMaterial,
    Vu: float, # Ultimate shear demand (kips)
    plate_thickness: float, plate_length: float,
    bolt_dia: float, n_bolts: int, weld_size: float
) -> list:
    results = []
    
    # 1. Bolt Shear (Single shear for single plate)
    Ab = math.pi * (bolt_dia**2) / 4.0
    cap_bolt_shear = bolt_shear(bolt_mat.Fnv, Ab, n_shear_planes=1) * n_bolts
    results.append({"limit_state": "Bolt Shear", "capacity": cap_bolt_shear, "demand": Vu})
    
    # 2. Bolt Bearing on Plate
    cap_bearing = bolt_bearing(bolt_dia, plate_thickness, plate_mat.Fu) * n_bolts
    results.append({"limit_state": "Bolt Bearing on Plate", "capacity": cap_bearing, "demand": Vu})
    
    # 3. Bolt Bearing on Beam Web
    cap_bearing_beam = bolt_bearing(bolt_dia, beam.tw, beam_mat.Fu) * n_bolts
    results.append({"limit_state": "Bolt Bearing on Beam Web", "capacity": cap_bearing_beam, "demand": Vu})
    
    # 4. Plate Shear Yielding
    Agv = plate_thickness * plate_length
    cap_shear_yield = shear_yielding(Agv, plate_mat.Fy)
    results.append({"limit_state": "Plate Shear Yielding", "capacity": cap_shear_yield, "demand": Vu})
    
    # 5. Weld to HSS Column
    # Two fillet welds, one on each side of the plate
    cap_weld = fillet_weld_shear(weld_mat.Fexx, weld_size*16, plate_length) * 2
    results.append({"limit_state": "Fillet Weld to HSS", "capacity": cap_weld, "demand": Vu})
    
    # 6. HSS Wall Punching Shear (Simplified check for single plate)
    # The weld transfers shear to the HSS wall.
    # Yielding of the HSS wall: phi * 0.6 * Fy * t * L
    cap_hss_shear = 1.00 * 0.60 * col_mat.Fy * col.tdes * plate_length * 2
    results.append({"limit_state": "HSS Wall Shear Yielding", "capacity": cap_hss_shear, "demand": Vu})
    
    return results

def check_shear_welded_w_hss(
    beam: WShape, col: HSSShape, 
    beam_mat: SteelMaterial, col_mat: SteelMaterial, 
    plate_mat: SteelMaterial, weld_mat: WeldMaterial,
    Vu: float, # Ultimate shear demand (kips)
    plate_thickness: float, plate_length: float,
    weld_size_beam: float, weld_size_col: float
) -> list:
    results = []
    
    # 1. Plate Shear Yielding
    Agv = plate_thickness * plate_length
    cap_shear_yield = shear_yielding(Agv, plate_mat.Fy)
    results.append({"limit_state": "Plate Shear Yielding", "capacity": cap_shear_yield, "demand": Vu})
    
    # 2. Weld to Beam Web (Assume C-shaped or two vertical lines)
    # Simplified as two vertical fillet welds for pure shear
    cap_weld_beam = fillet_weld_shear(weld_mat.Fexx, weld_size_beam*16, plate_length) * 2
    results.append({"limit_state": "Fillet Weld to Beam Web", "capacity": cap_weld_beam, "demand": Vu})
    
    # 3. Weld to HSS Column
    cap_weld_col = fillet_weld_shear(weld_mat.Fexx, weld_size_col*16, plate_length) * 2
    results.append({"limit_state": "Fillet Weld to HSS", "capacity": cap_weld_col, "demand": Vu})
    
    return results
