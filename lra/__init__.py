"""Linux Risk Assessment Tool (LRA).

Valuta automaticamente una macchina Linux integrando piu' strumenti
(Lynis, rkhunter, chkrootkit, ClamAV, ss, apt, OpenSCAP, debsums, ufw),
assegna a ogni problema un rischio = impatto x probabilita' e mostra
il tutto in una tabella.
"""
__version__ = "0.1.0"
