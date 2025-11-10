import numpy as np
from .units import Q, u
from .savetolatex import SaveVariableLatex as svl, SaveTextLaTeX as stl

""" Berechnet die Tragfaehigkeit eines Bauteils an gewaehlten Stelle.
    Die Tragfaehigkeit wird in Abhaengigkeit von der Beanspruchungsbeanspruchung
    (Zug, Druck, Biegung, Torsion) und der effektiven Durchmesser
    (d_eff) berechnet.
    Symbole: 
    - Formzahl:                         alpha_sigma
    - Kerbwirksungszahl:                beta_sigma
    - Effektiver Durchmesser:           d_eff
    - Zugfestigkeit:                    sigma_B
    - Zugstreckgrenze:                  sigma_S
    - Biegewechselfestigkeit:           sigma_bW
    - Zug/Druck-Wechselfestigkeit:      sigma_zdW
    - Torsionswechselfestigkeit:        tau_tW
    - Technologischer Groeßeneinflussfaktor K_1: K_1
    - Geometrischer Groeßeneinflussfaktor K_2: K_2
    Bezeichnungen:
    - Beanspruchung: Beanspruchungsart (Zug, Druck, Biegung, T
"""

# Nachweis des Vermeidens von Dauerbrüchen
def sigma_mv(sigma_zdm, sigma_bm, tau_tm):
    return np.sqrt( (sigma_zdm + sigma_bm)**2 + 3 * tau_tm **2 )

def tau_mv(sigma_mv):
    return sigma_mv / np.sqrt(3)

def wirkende_spannung(Q, d, beanspruchung, d_i=0):
    """ Berechnet die wirkenden Spannungen nach Tabelle 1 DIN 743-1
        Q ist entweder die Amplitude oder Mittelwert """
    if 'b' in beanspruchung.lower():
        W_b = np.pi / 32 * ( d ** 4 - d_i ** 4 ) / d 
        return (Q / W_b).to(u.newton / u.mm**2)
    elif 't' in beanspruchung.lower():
        W_t = np.pi / 16 * ( d ** 4 - d_i ** 4 ) / d 
        return (Q / W_t).to(u.newton / u.mm**2)
    else: 
        A = np.pi / 4 * (d ** 2 - d_i ** 2 )
        return ( Q / A ).to(u.newton / u.mm**2)

def K_1(d_eff, dauerfestigkeit):
    """ Technologischer Groeßeneinflussfaktor K_1 nach 
        DIN 743-2 fuer Verguetungsstaehle."""
    # Gl. (12) DIN 743-3 - Zugfestigkeit von Verguetungsstaehlen
    if 'festigkeit' in dauerfestigkeit.lower():
        # Zugfestigkeit von Verguetungsstaehlen
        if d_eff <= Q(16, u.mm):
            return 1
        elif d_eff <= Q(300, u.mm):
            d_B = Q(16, u.mm)
            return 1 - .26 * np.log10( d_eff / d_B )
        else: 
            return .67
    # Gl. (14) DIN 743-3
    else: # Streckgrenze von Verguetungsstaehlen
        if d_eff < Q(16, u.mm):
            return 1
        elif d_eff < Q(300, u.mm):
            d_B = Q(16, u.mm)
            return 1 - .34 * np.log10( d_eff / d_B)
        else: 
            return .57

def K_2(d, beanspruchung):
    """ Geometrischer Größeneinflussfaktor K_2 nach DIN 743-2"""
    # Gl. (15) DIN 743-2
    if 'zd' in beanspruchung.lower():
        return Q(1, u.dimensionless)
    # Gl. (16) DIN 743-2
    else:
        if Q(7.5, u.mm) <= d < Q(150, u.mm):
            # Gl. (16) DIN 743-2
            return Q(1 - .2 * (np.log10( d / Q(7.5, u.mm) )) / np.log10(20), u.dimensionless)
        else:
            return Q(.8, u.dimensionless)
        
def K_3(d, beanspruchung):
    """ Geometrischer Groesseneinflussfaktor K_3
        """
    if 'torsion' in beanspruchung.lower():
        if ( d >= Q(7.5, u.mm) ) and ( d < Q(150, u.mm) ):
            return 1 - .2 * np.log10(alpha_tau) * np.log10( d / Q(7.5, u.mm) ) / np.log10( 20 )
        elif d >= 150:
            return 1 - .2 * np.log10( alpha_tau )
    else:
        if ( d >= Q(7.5, u.mm) ) and ( d < Q(150, u.mm) ):
            return 1 - .2 * np.log10(alpha_sigma) * np.log10( d / Q(7.5, u.mm) ) / np.log10( 20 )
        elif d >= 150:
            return 1 - .2 * np.log10( alpha_sigma )

def K_sigmatau(beta_sigma, K_2, K_Fsigmatau, K_V):

    return ( beta_sigma / K_2 + 1 / K_Fsigmatau - 1 ) / K_V

def G(d, D, r, t, beanspruchung, wellenabsatz, index):
    """ Berechnet das bezogene Spannungsgefaelle G' 
        Tabelle 2 DIN 743-2"""
    if ( d/D > 0.67 ) and ( r > 0 ):
        phi = ( 4 * np.sqrt( t / r ) + 2 ) ** ( -1 )
    else:
        phi = 0
    if ('freistich' in wellenabsatz.lower()) or ('absatz' in wellenabsatz.lower()):
        dc = {'zd': 2.3 * ( 1 + phi ) / r,
              'b': 2.3 * ( 1 + phi ) / r,
              't': 1.15 / r
        }
        G = dc[beanspruchung]
    else:
        dc = {'zd': 2 * ( 1 + phi ) / r,
              'b': 2 * ( 1 + phi ) / r,
              't': r ** ( -1 )
        }
        G = dc[beanspruchung]
    print(f'Stelle: {index}, wellenabsatz: {wellenabsatz}, beanspruchung: {beanspruchung}\n'
          f"\tG': {G}\n"
          f'\tBedingung d/D > 0.67: {d/D > .67}\n'
          f'\tBedingung r > 0: {r > 0}\n')
    
    svl('delta_'+index, d/D)
    svl('phi_'+index, phi)
    svl('G_'+index+beanspruchung, G)

    return G

def stueckzahl(G, sigma_S):
    """ Berechnet die Stueckzahl n fuer verguetete Wellen
        Gl. (5) DIN 743-2 """
    return 1 + np.sqrt( G * u.mm ) * 10 ** ( - ( .33 + sigma_S / Q( 712, u.newton / ( u.mm ** 2 ) )  ) )

def formzahl(d, D, r, t, beanspruchung, wellenabsatz, index):
    """ Berechnet die Formzahl nach 5.2 und Tabelle 3 DIN 743-2 """
    if ('absatz' in wellenabsatz.lower()) or ('freistich' in wellenabsatz.lower()):
        dc = {'zd': [0.62,  3.5, 0  , 0],
              'b':  [0.62,  5.8, 0.2, 3],
              't':  [3.4 , 19  , 1  , 2]
              }
        A, B, C, z = dc[beanspruchung.lower()]
    else:
        dc = {'zd': [0.22,  1.37, 0, 0],
              'b':  [0.2 ,  2.75, 0, 0],
              't':  [0.7 , 10.3 , 0, 0]
              }
        A, B, C, z = dc[beanspruchung.lower()]

    svl('A_'+index+beanspruchung+'const', Q(A, u.dimensionless))
    svl('B_'+index+beanspruchung+'const', Q(B, u.dimensionless))
    svl('C_'+index+beanspruchung+'const', Q(C, u.dimensionless))
    svl('z_'+index+beanspruchung+'const', Q(z, u.dimensionless))
    svl('rt_'+index, Q(r/t, u.dimensionless))
    svl('Delta_'+index, Q(d/D, u.dimensionless))
    
    alpha_sigma_tau = 1 + np.sqrt( A * r / t + 2 * B * r / d * ( 1 + 2 * r / d) ** 2 + C * ( r / t ) ** z * d / D ) ** (-1)
    print(f'Stelle {index}, beanspruchung: {beanspruchung}, wellenabsatz: {wellenabsatz}\n'
          f'\tformzahl: {(alpha_sigma_tau).magnitude}\n'
          f'\tBedingung r/t >= 0.03: {(r/t).magnitude >= .03}\n'
          f'\tBedingung d/D <= 0.98: {(d/D).magnitude <= .98}\n'
          f'\tBedingung alpha_sigma,tau <= 6: {(alpha_sigma_tau).magnitude <= 6}\n'
          f'\talpha_sigma,tau: {alpha_sigma_tau}\n')
    svl('formzahl_'+index+beanspruchung, alpha_sigma_tau)
    return alpha_sigma_tau

def beta_sigma_tau(alpha, n):
    """ Kerbwirkungszahl nach Gl. (4) DIN 743-2"""
    return alpha / n      

def K_Fsigma(sigma_Bd, beanspruchung, Rz=Q(20, u.micrometer)):
    """ Einflussfaktor der Oberflaechenrauheit DIN 743-2 Gl. (18) und (19) """
    K_Fsigma = 1 - .22 * np.log10( Rz / Q(1, u.micrometer ) ) * ( np.log10( sigma_Bd / Q(20, u.newton / ( u.mm ** 2 ) ) ) - 1 )
    if 't' in beanspruchung.lower():
        return .575 * K_Fsigma + .425
    
    return K_Fsigma

def K(beta, K_2, K_F, K_V=1):
    """ Gesamteinflussfaktor Gl. (8) und (9) DIN 743-1 """
    return ( beta / K_2 + 1 / K_F - 1 ) / K_V

def psi_K(K_1, sigma_B, _WK,):
    """ Einflussfaktoren der Mittelspannungsempfindlichkeiten
        nach Gl. (20), (21) und (22) DIN 743-1 """
    return _WK / ( 2 * K_1 * sigma_B - _WK)

def BedingungRS(_FK, _WK, psi_sigmatauK):
    " Rechte Handseite der Bedingung Fall 2 Abs. 4.3 DIN 743-1 "
    return (_FK - _WK ) / ( _WK - _FK * psi_sigmatauK)

def BedingungLS(_mv, _a):
    " Linke Handseite der Bedingung Fall 2 Abs. 4.3 DIN 743-1 "
    return _mv / _a

def _ADK(_WK, ksi_K, _mv, _a):
    """ Ertragbare Amplituden nach Gl. (15), (16) und (17) DIN 743-1 """
    return _WK / ( 1 + ksi_K * _mv / _a)

def K_2F(beanspruchung, welle):
    """ Statische Stützwirkung nach Tab. 3 DIN 743-1 """
    #dc = {'Vollwelle': [1, 1.2, 1.2], 'Hohlwelle': [1, 1.1, 1  ]}
    if 'zd' in beanspruchung.lower():
        return 1*u.dimensionless
    elif 'b' in beanspruchung.lower():
        if 'voll' in welle:
            return 1.2*u.dimensionless
        else:
            return 1.1*u.dimensionless
    elif 't' in beanspruchung.lower():
        if 'voll' in welle:
            return 1.2*u.dimensionless
        else:
            return 1*u.dimensionless

def gamma_F(beanspruchung, alpha_sigma, beta_sigma):
    if 't' in beanspruchung.lower():
        return 1*u.dimensionless
    
    cond = max(alpha_sigma.magnitude, beta_sigma.magnitude)
    thresholds = {
        3: 1.15*u.dimensionless,
        2: 1.10*u.dimensionless,
        1.5: 1.05*u.dimensionless,
        0: 1.00*u.dimensionless
    }

    return next(value for threshold, value in sorted(thresholds.items(), reverse=True) if cond >= threshold)

def _WK(_W, K_1, K_sigma):
    return _W * K_1 / K_sigma

def _FK(K_1, K_2F, gamma_F, sigma_Sd, beanspruchung):
    """ Berechnet die Fließfgrenzen nach Gl. (31) und (32) DIN 743-1"""
    # Gl. (31) DIN 743-1, sigma_zd,bFK
    ans = K_1 * K_2F * gamma_F * sigma_Sd
    # Gl. (32) DIN 743-1, tau_tFK
    if 't' in beanspruchung.lower():
        ans /= np.sqrt(3)
    return ans 


def sicherheit(q, max, beanspruchung=''):
    if beanspruchung.lower() != '':
        return max / q
    for i in range(len(max)):
        if max[i] == 0:
            max[i]  = 1 * u.newton / u.mm**2  # Avoid division by zero
        if q[i] == 0:
            q[i]  = 1 * u.newton / u.mm**2  # Avoid division by zero
    else:
        #   q = [sigmazdFK, sigmabFK, tautFK]
        #   max = [sigmazdmax, sigmabmax, tautmax]
        return np.sqrt( (max[0] / q[0] + max[1] / q[1])**2 + ( max[2] / q[2])**2 ) ** (-1)