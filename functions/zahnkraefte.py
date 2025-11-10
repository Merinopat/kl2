import numpy as np

def teil(z, mt):
    """ Berechnet den Teilkreisdurchmesser [mm]
        z: Anzahl der Zähne
        mt: Stirnmodul [mm]
    """
    return z * mt

def kopf(z, mn, beta):
    """ Berechnet den Kopfkreisdurchmesser [mm]
        z: Anzahl der Zähne
        mn: Normalmodul [mm]
        beta: Kopfneigung [rad]
    """
    return mn * ( 2 + z / np.cos( beta ) )

def fuss(z, mn, mt):
    """ Berechnet den Fusskreisdurchmesser [mm]
        z: Anzahl der Zähne
        mn: Normalmodul [mm]
        mt: Stirnmodul [mm]
    """
    return teil(z, mt) - 2.5 * mn

def achs(z_1, z_2, mt):
    """ Berechnet den Null-Achsabastand 
        z_1: Anzahl der Zähne des ersten Rades
        z_2: Anzahl der Zähne des zweiten Rades
        mt: Stirnmodul [mm]
    """
    return mt * ( z_1 + z_2 ) / 2