# -*- coding: utf-8 -*-
"""Clasificador de gramáticas según la Jerarquía de Chomsky."""
from __future__ import annotations
from typing import List, Tuple
from gramatica import Gramatica, EPS_SET

TIPO3 = "Tipo 3: Gramática Regular (derecha-lineal)"
TIPO2 = "Tipo 2: Gramática Libre de Contexto"
TIPO1 = "Tipo 1: Gramática Sensible al Contexto"
TIPO0 = "Tipo 0: Gramática Recursivamente Enumerable"


def _es_no_terminal(simbolo: str, nts: set) -> bool:
    return simbolo in nts


def _rhs_es_derecha_lineal(rhs: List[str], nts: set) -> bool:
    if not rhs:
        return True
    if any(_es_no_terminal(s, nts) for s in rhs[:-1]):
        return False
    terminales = [s for s in rhs if s not in nts]
    if len(terminales) == 0:
        return False
    if _es_no_terminal(rhs[-1], nts):
        return all((s not in nts) for s in rhs[:-1])
    else:
        return all((s not in nts) for s in rhs)


def clasificar(gramatica: Gramatica) -> Tuple[str, List[str]]:
    nts = set(gramatica.no_terminales())
    explicacion: List[str] = []

    permite_epsilon = False
    s_en_rhs = False
    for A, alts in gramatica.reglas.items():
        for rhs in alts:
            if len(rhs) == 0:
                if A == gramatica.inicial:
                    permite_epsilon = True
                    explicacion.append(f"ε permitido en {A} por ser símbolo inicial.")
                else:
                    explicacion.append(f"ε en {A} no permitido → viola Tipo 3.")
                    s_en_rhs = True
            else:
                if not _rhs_es_derecha_lineal(rhs, nts):
                    explicacion.append(f"{A} -> {' '.join(rhs)} no es derecha-lineal.")
                    s_en_rhs = True
                for s in rhs:
                    if s == gramatica.inicial:
                        s_en_rhs = True
    es_tipo3 = (not s_en_rhs)
    if es_tipo3:
        explicacion.append("Todas las producciones cumplen forma derecha-lineal.")
        return TIPO3, explicacion

    tipo2_ok = True
    for A, alts in gramatica.reglas.items():
        if A not in nts:
            explicacion.append(f"Lado izquierdo {A} no es no terminal.")
            tipo2_ok = False
            break
    if tipo2_ok:
        explicacion.append("Cada producción tiene un único no terminal en el lado izquierdo → GLC.")
        return TIPO2, explicacion

    tipo1_ok = True
    for A, alts in gramatica.reglas.items():
        lhs_len = len(A)
        for rhs in alts:
            rhs_len = len(rhs)
            if lhs_len > rhs_len:
                explicacion.append(f"|{A}|={lhs_len} > |{' '.join(rhs) or 'ε'}|={rhs_len} → viola |α|≤|β|.")
                tipo1_ok = False
    if tipo1_ok:
        explicacion.append("Se cumple |α| ≤ |β| en todas las producciones → Sensible al contexto.")
        return TIPO1, explicacion

    explicacion.append("No cumple restricciones de Tipos 1–3 → Tipo 0.")
    return TIPO0, explicacion


def explicar_detallado(gramatica: Gramatica) -> Tuple[str, List[str]]:
    tipo, explicacion_base = clasificar(gramatica)
    nts = gramatica.no_terminales()
    terms = gramatica.terminales()

    pasos: List[str] = []
    pasos.append(f"1) Símbolo inicial: {gramatica.inicial}.")
    pasos.append(f"2) Conjunto de no terminales: {', '.join(nts)}.")
    pasos.append(
        "3) Conjunto de terminales: "
        + (", ".join(terms) if terms else "ninguno identificado explícitamente.")
    )

    pasos.append("4) Producciones analizadas:")
    for A, alts in gramatica.reglas.items():
        rhs_strings = []
        for rhs in alts:
            rhs_strings.append(" ".join(rhs) if rhs else "ε")
        pasos.append(f"   {A} -> " + " | ".join(rhs_strings))

    pasos.append("5) Evaluación según la jerarquía de Chomsky:")
    pasos.extend(explicacion_base)
    pasos.append(f"Conclusión: la gramática se clasifica como: {tipo}.")
    return tipo, pasos
