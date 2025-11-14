# -*- coding: utf-8 -*-
"""Módulo para analizar gramáticas formales en formato simple o BNF."""
from __future__ import annotations
from typing import Dict, List
import re

EPS_SET = {"ε", "eps", "epsilon", "empty", "λ"}
PROD_RE = re.compile(r"\s*(.*?)\s*(?:->|→)\s*(.*)")

class Gramatica:
    def __init__(self, simbolo_inicial: str, reglas: Dict[str, List[List[str]]]):
        self.inicial = simbolo_inicial
        self.reglas = reglas

    def no_terminales(self) -> List[str]:
        return list(self.reglas.keys())

    def terminales(self) -> List[str]:
        nts = set(self.reglas.keys())
        terms = set()
        for rhs_list in self.reglas.values():
            for rhs in rhs_list:
                for s in rhs:
                    if s not in nts and s not in EPS_SET:
                        terms.add(s)
        return sorted(terms)

    def __repr__(self) -> str:
        lineas = []
        for A, alts in self.reglas.items():
            rhs = [" ".join(p) if p else "ε" for p in alts]
            lineas.append(f"{A} -> {' | '.join(rhs)}")
        return "\n".join(lineas)


def _tokenizar(rhs: str) -> List[str]:
    rhs = rhs.strip()
    if rhs in EPS_SET:
        return []
    tokens = []
    i = 0
    while i < len(rhs):
        c = rhs[i]
        if c.isspace():
            i += 1
            continue
        if c in {'"', "'"}:
            quote = c
            j = i + 1
            buf = []
            while j < len(rhs) and rhs[j] != quote:
                buf.append(rhs[j])
                j += 1
            tokens.append(''.join(buf))
            i = j + 1
            continue
        j = i
        while j < len(rhs) and not rhs[j].isspace() and rhs[j] not in {'|'}:
            j += 1
        chunk = rhs[i:j]
        k = 0
        buf = []
        while k < len(chunk):
            if chunk[k].isupper():
                if buf:
                    tokens.append(''.join(buf))
                    buf = []
                tokens.append(chunk[k])
                k += 1
            else:
                buf.append(chunk[k])
                k += 1
        if buf:
            tokens.append(''.join(buf))
        i = j
    return [t for t in tokens if t]


def analizar_gramatica(texto: str) -> Gramatica:
    reglas: Dict[str, List[List[str]]] = {}
    simbolo_inicial = None
    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea or linea.startswith('#'):
            continue
        m = PROD_RE.match(linea)
        if not m:
            raise ValueError(f"Línea inválida (usa '->' o '→'): {linea}")
        izquierda, derecha = m.group(1).strip(), m.group(2).strip()
        if simbolo_inicial is None:
            simbolo_inicial = izquierda
        alternativas = [a.strip() for a in derecha.split('|')]
        rhs_listas = [_tokenizar(a) for a in alternativas]
        reglas.setdefault(izquierda, []).extend(rhs_listas)
    if simbolo_inicial is None:
        raise ValueError("No se encontraron producciones.")
    return Gramatica(simbolo_inicial, reglas)
