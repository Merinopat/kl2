import numpy as np
from .units import Q, u
from .savetolatex import SaveVariableLatex as svl, SaveTextLaTeX as stl

""" Dieses Modul Berechnet die Lagerlebensdauer der jeweiligen Lager nach DIN ISO 281.
    Es sind folgende Lagerarten zu betrachten:
    - Kugellager (unter dem...)
        -> Schraegkugellager (eigene Funktion)
    - Rollenlager

    Gegebene Groessen:
        - Zeitanteil des Gangs 1:               q1 [%]
            -> Predefiniert zu 10%
        - Zeitanteil des Gangs 2:               q2 [%]
            -> Predefiniert zu 90%
        - Lebensdauerbeiwert Lager:             alpha_iso [-]
            -> Predefiniert zu 1
        - Erlebenswahrscheinlichkeit
            -> Predefiniert zu 99%
    
    Definierte Groessen:
        - Lebensdauerbeiwert fuer
            Zuverlaessigkeit:                   alpha_1 [-]
            -> Aus DIN ISO 281
                --> Tab. 12: alpha = 0.25
        - Symbol der erweiterten
            Lebensdauerberechnung
            -> Aus DIN ISO 281 Tab. 12:         L_1m

    Schraegkugellager Daten:
        - Druckwinkel:                          alpha [°]
            -> Aus Datenblaettern:
        - Weibull Exponent:                     e [-]
            -> Aus DIN ISO 281
                --> Tab. 3: e = 1.14

    Rollenlager:
        - Druckwinkel:                          alpha [°]
            -> Aus Datenblaettern meistens 
                0° (reine radiale Belastung)

    Benoetigte Variablen:
        - Axiale Lagerlast:                     F_a [kN]
        - Radiale Lagerlast:                    F_r [kN]
        - Faktor für die Berechnung 
            der statischen Tragzahl:            f_0 [N] 
            -> Bei Kugellagern
                entnommen aus Datenblaettern
        - Dynamische Tragzahl:                  C_r [N]
            -> Aus jeweiliger Komponente
                entnommen
        - Statische Tragzahl:                   C_0r [N]
            -> Aus jeweiliger Komponente
                entnommen
        - Weibull-Exponent:                     e [-]
            -> Aus DIN ISO 281 bestimmbar 
                (anhand Interpolation)
        - Drehzahl in Gang 1:                   n1 [U/min]
        - Drehzahl in Gang 2:                   n2 [U/min]
            -> Ist der so genannte Leerlauf. 
                Nur Antriebswelle (X-Anordnung)
                ist staendig betriebsfaehig.
                Es gilt: n2=n1

    Benoetigte Bezeichnungen:
        - Suffix:                               suffix
            -> Zur Speicherung der Variablen
        - Name des Lagers:                      name
            -> Gibt die Namen des Lagers aus
        - Art des Lagers:                       art
            -> Bezeichnet die Lagerart
"""

def Belastungsverhaeltnis(Fa, Fr):
    """ Berechnet das Belastungsverhaeltnis """
    return np.abs(Fa / Fr)

def RadialeBelastung(Fr, Fa, X, Y):
    """ Berechnet die radiale Belastung nach
        DIN ISO 281 S. 16 G. 3 """
    return X * Fr + Y * Fa

def RadialeBelastungSchaeffler(p, Pr, n1, n2, q1, q2, alpha_iso):
    """ Berechnet die dynamische aequivalente radiale Belastung
        anhand der Drehzahlen ni und Zeitanteilen qi """
    return ( ( q1*n1*Pr**p + q2*n2*Pr**p ) / alpha_iso / (q1*n1 + q2*n2) )**(1/p)

def Drehzahl_Schaeffler(n1, n2, q1, q2):
    """ Berechnet die aequivalente Drehzahl anhand der Drehzahlen 
        ni und Zeitanteilen qi nach Schaeffler """
    return (q1 * n1 + q2 * n2 ).to( 1 / u.minute)

def NominelleLebensdauerUmdrehungen(Cr, P, p):
    """ Berechnet die Nominelle Lebensdauer in Millionen Umdrehungen """
    # return ( C_r / P ) ** p * Q(1, 'megarevolutions')
    return ( Cr / P ) ** p

def NominelleLebensdauerStunden(L_10, n):
    """ Berechnet die Nominelle Lebensdauer in Stunden """
    return (1e6 * L_10 / n).to('h')
     
def ErweiterteLebensdauer(L, alpha_iso, alpha_1):
    """ Berechnet die nominelle Lagerlebensdauer 
        Kann beliebig in Millionen Umdrehungen 
        Stunden oder sein!"""
    return L * alpha_iso * alpha_1


def Schraegkugellager(F_a, F_r, n1, n2, q1, q2, C_r, C_0r, alpha, suffix, name, alpha_iso, alpha_1):
    """ Berechnet die Lagerlebensdauer (einreihiges Schraegkugellager) der X-Anordnung """
    # Belastungsverhaeltnis
    bv = Belastungsverhaeltnis(F_a, F_r)
    # Berechnungsvorschrift nach DIN ISO 281
                    # alpha: [e, X, Y] fuer F_a / F_r > e
    intel = {20: [ .57, .43, 1   ],
             25: [ .68, .41,  .87],
             30: [ .8 , .39,  .76],
             35: [ .95, .37,  .66], 
             40: [1.14, .35,  .57],
             45: [1.34, .33,  .5 ]
    }
    # Iteration fuer alpha, e, X und Y
    if ( alpha in intel ) and ( bv > intel[alpha][0] ):
        bv_eq = r"""\frac{F\ta}{F\tr} = \zwert{bv_""" + suffix + r"""} > \zwert{e_""" + suffix + r"""} = e """
        # Weibull-Exponent
        e, X, Y = intel[alpha]
    else:
        bv_eq = r"""\frac{F\ta}{F\tr} = \zwert{bv_""" + suffix + r"""} \leq \zwert{e_""" + suffix + r"""} = e """
        e = intel[alpha][0]
        X, Y = 1, 0

    # Dynamische aequivalente radiale Belastung
    P_r = RadialeBelastung(F_r, F_a, X, Y)

    # Dynamische aequivalente radiale Belastung mit
    #   veraenderlicher Drehzahl
    # Antriebswelle dreht sich mit konstanter Drehzahl']
    P = RadialeBelastungSchaeffler(p=3, Pr=P_r, n1=n1, n2=n2,
                                   q1=q1, q2=q2, alpha_iso=alpha_iso)
    
    # Nominelle Lebensdauer in Millionen Umdrehungen
    L_10 = NominelleLebensdauerUmdrehungen(Cr=C_r, P=P, p=3)

    # Drehzahl nach Schaeffler
    n = Drehzahl_Schaeffler(n1=n1, n2=n2, q1=q1, q2=q2)

    # Nominelle Lebensdauer in Stunden
    L_10h =  NominelleLebensdauerStunden(L_10, n=n)

    # Erweiterte Lebensdauerberechnung in Stunden
    L_1mh = ErweiterteLebensdauer(L_10h, 
                                  alpha_iso=alpha_iso,
                                  alpha_1=alpha_1
    )

    # Gibt die Variablen aus
    print(f'Lager {suffix}, {name}\n'
          f'\tDynamische Tragzahl C_r:\t{C_r}\n'
          f'\tBelastungsverhaeltnis F_a/F_r:\t{bv}\n'
          f'\tDynamischer Radiallastfaktor X:\t{X}\n'
          f'\tDynamischer Axiallastfaktor X:\t{Y}\n'
          f'\tDynamische aequivalente radiale Belastung P_r:\t{P_r}\n'
          f'\tDynamische aequivalente Belastung P_r:\t{P}\n'
          f'\tEmpfohlene Mindestbelastung, P > C_0 / 100, erhalten?\t{(P_r  / C_0r).magnitude > 1/100}\n'
          f'\tAqueivaltene Drehzahl n:\t{n}\n'
          f'\tNominelle Lebensdauer:\t{L_10}\n'
          f'\tNominelle Lebensdauer in Stunden:\t{L_10h}\n'
          f'\tModifizierte Lebensdauer:\t{L_1mh}'
          )

    # Speichert die Variablen
    svl('bv_'+suffix, bv)
    svl('e_'+suffix, Q(e, u.dimensionless))
    svl('X_'+suffix, Q(X, u.dimensionless))
    svl('Y_'+suffix, Q(Y, u.dimensionless))
    svl('P_r'+suffix, P_r)
    svl('P_'+suffix, P)
    svl('L_10'+suffix, L_10)
    svl('L_10h'+suffix, L_10h)
    svl('L_1mh'+suffix, L_1mh)

    # Speichert die Texte
    stl('belastungsverhaeltnis_lagerlebensdauer_'+suffix, bv_eq)

def Kugellager(F_a, F_r, n1, n2, q1, q2, f_0, C_r, C_0r, suffix, name, alpha_iso, alpha_1):
    """ Berechnet die Lagerlebensdauer eines einreihigen Kugellagers"""
    # Belastungsverhaeltnis
    bv = Belastungsverhaeltnis(F_a, F_r)
    rel_ax = f_0 * F_a / C_0r
    # Berechnungsvorschrift nach DIN ISO 281
    e = np.interp(f_0 * F_a / C_0r,
                        # Relative Axiallastformel Spalte 2 nach DIN ISO 281 Tab. 3
                    [0.172, 0.345, 0.689, 1.03, 1.38, 2.07, 3.45, 5.17, 6.89],
                        # Relative Axiallastwerte Spalte 2 nach DIN ISO 281 Tab. 3
                    [.19, .22, .26, .28, .3, .34, .38, .42, .44]
                        # Weibull-Exponenten letzte Spalte nach DIN ISO 281 Tab. 3
    )

    # Tab. 3 DIN ISO 281 
    if bv <= e:
        X, Y = 1, 0
        # Belastungsverhaeltnis Text
        bv_eq = r"""\frac{F\ta}{F\tr} = \zwert{bv_""" + suffix + r"""} \leq \zwert{e_""" + suffix + r"""} = e """
        text  = f'%BV=<e\nF\"ur das Lager {suffix} ist die Interpolation f\"ur die dynamischen Lastfaktoren $X$ und $Y$ nicht n\"otig, '
        text += f'da die radiale Last die axiale \"uberw\"altigt.'
    else:
        text  = f'%BV>e\nDas Lager {suffix} besitzt unvermeidbare axiale L\"aste, weshalb der dynamische Axiallastfaktor $Y$ interpoliert ' 
        text += f'werden muss. Der radiale Lastfaktor $X$ ist konstant.\n'
        X = .56
        Y = np.interp(e, # Weibull-Exponent
                        [.19, .22, .26, .28, .3, .34, .38, .42, .44], 
                            # Weibull-Exponenten nach DIN ISO 281 Tab. 3
                        [2.3, 1.99, 1.71, 1.55, 1.45, 1.31, 1.15, 1.04, 1]
        )                   # Dynamischer Axiallastfaktor nach DIN ISO 281 Tab. 3
        bv_eq = f'\t' + r"""\frac{F_a}{F_r} = \zwert{bv_"""+ suffix + r"""} > \zwert{e_""" + suffix + r"""} = e """

    # Dynamische aequivalente radiale Belastung
    P_r = RadialeBelastung(F_r, F_a, X, Y)

    # Dynamische aequivalente radiale Belastung mit
    #   veraenderlicher Drehzahl
    # Antriebswelle dreht sich mit konstanter Drehzahl
    P = RadialeBelastungSchaeffler(p=3, Pr=P_r, n1=n1, n2=n2,
                                   q1=q1, q2=q2, alpha_iso=alpha_iso)

    # Nominelle Lebensdauer in Millionen Umdrehungen
    L_10 = NominelleLebensdauerUmdrehungen(Cr=C_r, P=P, p=3)

    # Drehzahl nach Schaeffler
    n = Drehzahl_Schaeffler(n1=n1, n2=n2, q1=q1, q2=q2)
    
    # Nominelle Lebensdauer in Stunden
    L_10h = NominelleLebensdauerStunden(L_10, n=n)

    # Erweiterte Lebensdauerberechnung in stunden
    L_1mh = ErweiterteLebensdauer(L_10h, alpha_iso=alpha_iso, alpha_1=alpha_1)

    # Gibt die Variablen aus
    print(f'Lager {suffix}, {name}\n'
          f'\tDynamische Tragzahl C_r:\t{C_r}\n'
          f'\tStatische Tragzahl C_0r:\t{C_0r}\n'
          f'\tBerechnungsfaktor f_0:\t{f_0}\n'
          f'\tRelative Axiallast f_0 * F_a / C_0r:\t{rel_ax}\n'
          f'\tInterpolation:\t{f_0 * F_a / C_0r}\n'
          f'\tWeibull-Exponent e:\t{e}\n'
          f'\tBelastungsverhaeltnis F_a/F_r:\t{bv}\n'
          f'\tDynamischer Radiallastfaktor X:\t{X}\n'
          f'\tDynamischer Axiallastfaktor X:\t{Y}\n'
          f'\tDynamische aequivalente radiale Belastung P_r:\t{P_r}\n'
          f'\tDynamische aequivalente Belastung P_r:\t{P}\n'
          f'\tEmpfohlene Mindestbelastung, P > C_0 / 100, erhalten?\t{(P_r  / C_0r).magnitude > 1/100}\n'
          f'\tAqueivaltene Drehzahl n:\t{n}\n'
          f'\tNominelle Lebensdauer:\t{L_10}\n'
          f'\tNominelle Lebensdauer in Stunden:\t{L_10h}\n'
          f'\tModifizierte Lebensdauer:\t{L_1mh}'
    )

    # Speichert die Variablen
    svl('bv_'+suffix, bv)
    svl('f_0'+suffix, Q(f_0, u.dimensionless))
    svl('C_0r'+suffix, C_0r)
    svl('rel_ax'+suffix, Q(rel_ax, u.dimensionless))
    svl('e_'+suffix, Q(e, u.dimensionless))
    svl('X_'+suffix, Q(X, u.dimensionless))
    svl('Y_'+suffix, Q(Y, u.dimensionless))
    svl('P_r'+suffix, P_r)
    svl('P_'+suffix, P)
    svl('L_10'+suffix, L_10)
    svl('L_10h'+suffix, L_10h)
    svl('L_1mh'+suffix, L_1mh)

    # Speichert die Texte
    stl('belastungsverhaeltnis_lagerlebensdauer_'+suffix, bv_eq)
    stl('text_lagerlebensdauer_'+suffix, text)


def Rollenlager(F_a, F_r, n1, n2, q1, q2, C_r, C_0r, suffix, name, e, alpha, alpha_iso, alpha_1):
    """ Berechnet die Lagerlebensdauer eines einreihigen Rollenlagers"""
    # Belastungsverhaeltnis
    bv = Belastungsverhaeltnis(F_a, F_r)

    # DIN ISO 281
    e = 1.5 * np.tan(alpha)
    if alpha == 0 or bv < e:
        X, Y = 1, 0
    else: 
        X = .4
        Y = .4 * ( np.tan( alpha ) )**(-1)
    
    # Dynamische aequivalente radiale Belastung
    P_r = RadialeBelastung(F_r, F_a, X, Y)

    # Dynamische aequivalente radiale Belastung mit 
        # veraenderlicher Drehzahl
    P = RadialeBelastungSchaeffler(p=10/3, Pr=P_r, n1=n1, n2=n2,
                                    q1=q1, q2=q2, alpha_iso=alpha_iso)
    n = Drehzahl_Schaeffler(n1=n1, n2=n2, q1=q1, q2=q2)

    # Nominelle Lebensdauer in Millionen Umdrehungen
    L_10 = NominelleLebensdauerUmdrehungen(Cr=C_r, P=P, p=10/3)

    # Drehzahl nach Schaeffler

    # Nominelle Lebensdauer in Stunden
    L_10h = NominelleLebensdauerStunden(L_10, n)

    # Erweiterte Lebensdauerberechnung in stunden
    L_1mh = ErweiterteLebensdauer(L_10h, alpha_iso=alpha_iso, alpha_1=alpha_1)

    # Gibt die Variablen aus
    print(f'Lager {suffix}, {name}\n'
          f'\tDynamische Tragzahl C_r:\t{C_r}\n'
          f'\tBelastungsverhaeltnis F_a/F_r:\t{bv}\n'
          f'\tDynamischer Radiallastfaktor X:\t{X}\n'
          f'\tDynamischer Axiallastfaktor X:\t{Y}\n'
          f'\tDynamische aequivalente radiale Belastung P_r:\t{P_r}\n'
          f'\tDynamische aequivalente Belastung P_r:\t{P}\n'
          f'\tEmpfohlene Mindestbelastung, P > C_0 / 100, erhalten?\t{(P_r  / C_0r).magnitude > 1/100}\n'
          f'\tAqueivaltene Drehzahl n:\t{n}\n'
          f'\tNominelle Lebensdauer:\t{L_10}\n'
          f'\tNominelle Lebensdauer in Stunden:\t{L_10h}\n'
          f'\tModifizierte Lebensdauer:\t{L_1mh}'
          )

    # Speichert die Variablen
    svl('bv_'+suffix, bv)
    svl('e_'+suffix, Q(e, u.dimensionless))
    svl('X_'+suffix, Q(X, u.dimensionless))
    svl('Y_'+suffix, Q(Y, u.dimensionless))
    svl('P_r'+suffix, P_r)
    svl('P_'+suffix, P)
    svl('L_10'+suffix, L_10)
    svl('L_10h'+suffix, L_10h)
    svl('L_1mh'+suffix, L_1mh)

    # Speichert die Texte

def Lager(F_a, F_r, n1, n2, q1, q2, C_r, suffix, name, art, f_0=0, C_0r=0, e=0, alpha=0, alpha_iso=1, alpha_1=0.25):
    svl('C_r'+suffix, C_r)
    svl('C_0r'+suffix, C_0r)
    stl('lagername'+suffix, name)
    stl('lagerart'+suffix, art)
    if 'rollen' in art.lower():
        return Rollenlager(F_a, F_r, n1, n2, q1, q2, C_r, C_0r, suffix, name, e, alpha, alpha_iso, alpha_1)
    elif 'schraeg' in art.lower():
        return Schraegkugellager(F_a, F_r, n1, n2, q1, q2, C_r, C_0r, alpha, suffix, name, alpha_iso, alpha_1)
    else:
        return Kugellager(F_a, F_r, n1, n2, q1, q2, f_0, C_r, C_0r, suffix, name, alpha_iso, alpha_1)