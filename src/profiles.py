from dataclasses import dataclass

@dataclass
class WShape:
    name: str
    d: float    # Depth (in)
    bf: float   # Flange width (in)
    tf: float   # Flange thickness (in)
    tw: float   # Web thickness (in)
    kdes: float # Design distance from outer face of flange to web toe of fillet (in)
    
@dataclass
class HSSShape:
    name: str
    ht: float   # Height (in)
    b: float    # Width (in)
    tdes: float # Design wall thickness (in)

# Mock Database for Testing
# In a real application, this would be loaded from an AISC Shapes Database CSV file using pandas.
W_SHAPES = {
    "W14X90": WShape("W14X90", d=14.0, bf=14.5, tf=0.710, tw=0.440, kdes=1.31),
    "W16X50": WShape("W16X50", d=16.3, bf=7.07, tf=0.630, tw=0.380, kdes=1.03),
    "W18X50": WShape("W18X50", d=18.0, bf=7.50, tf=0.570, tw=0.355, kdes=0.972),
    "W24X68": WShape("W24X68", d=23.7, bf=8.97, tf=0.585, tw=0.415, kdes=1.03),
}

HSS_SHAPES = {
    "HSS10X10X1/2": HSSShape("HSS10X10X1/2", ht=10.0, b=10.0, tdes=0.465),
    "HSS12X12X5/8": HSSShape("HSS12X12X5/8", ht=12.0, b=12.0, tdes=0.581),
    "HSS8X8X3/8": HSSShape("HSS8X8X3/8", ht=8.0, b=8.0, tdes=0.349),
}

def get_w_shape(name: str) -> WShape:
    if name not in W_SHAPES:
        raise ValueError(f"W Shape {name} not found in database.")
    return W_SHAPES[name]

def get_hss_shape(name: str) -> HSSShape:
    if name not in HSS_SHAPES:
        raise ValueError(f"HSS Shape {name} not found in database.")
    return HSS_SHAPES[name]
