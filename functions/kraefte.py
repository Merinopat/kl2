import numpy as np

def resultierende_radial_Kraft(Fy, Fz):
    """ Berechnet die resultierende radialen Kraft [N]
        Fy: Radialkraft in y-Richtung [N]
        Fz: Radialkraft in z-Richtung [N]
    """
    return np.sqrt(Fy**2 + Fz**2)