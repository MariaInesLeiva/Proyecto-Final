# -*- coding: utf-8 -*-
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, Set, Tuple, List
import json

@dataclass
class AFD:
    estados: Set[str]
    alfabeto: Set[str]
    transiciones: Dict[Tuple[str, str], str]
    inicial: str
    finales: Set[str]

    def como_texto(self) -> str:
        lineas = []
        lineas.append("AFD")
        lineas.append(f"Estados: {sorted(self.estados)}")
        lineas.append(f"Alfabeto: {sorted(self.alfabeto)}")
        lineas.append(f"Inicial: {self.inicial}")
        lineas.append(f"Finales: {sorted(self.finales)}")
        lineas.append("Transiciones:")
        for (q, a), p in sorted(self.transiciones.items()):
            lineas.append(f"  δ({q}, {a}) = {p}")
        return "\n".join(lineas)

@dataclass
class AP:
    estados: Set[str]
    alfabeto_entrada: Set[str]
    alfabeto_pila: Set[str]
    transiciones: Dict[Tuple[str, str, str], Set[Tuple[str, str]]]
    inicial: str
    inicial_pila: str
    finales: Set[str]

    def como_texto(self) -> str:
        lineas = []
        lineas.append("Autómata de pila")
        lineas.append(f"Estados: {sorted(self.estados)}")
        lineas.append(f"Alfabeto de entrada: {sorted(self.alfabeto_entrada)}")
        lineas.append(f"Alfabeto de pila: {sorted(self.alfabeto_pila)}")
        lineas.append(f"Inicial: {self.inicial}")
        lineas.append(f"Inicial de pila: {self.inicial_pila}")
        lineas.append(f"Finales: {sorted(self.finales)}")
        lineas.append("Transiciones:")
        for (q, a, X), destinos in sorted(self.transiciones.items()):
            for p, gamma in destinos:
                lineas.append(f"  ({q}, {a}, {X}) -> ({p}, {gamma})")
        return "\n".join(lineas)

class Automata:
    def __init__(self, datos: Dict[str, Any]):
        self.datos = datos
        self.tipo = str(datos.get("tipo", "")).upper()

    def tipo_chomsky(self) -> str:
        if self.tipo in {"AFD", "DFA"}:
            return "Tipo 3: Gramática Regular"
        if self.tipo in {"AFND", "NFA"}:
            return "Tipo 3: Gramática Regular"
        if self.tipo in {"AP", "APD", "PDA"}:
            return "Tipo 2: Gramática Libre de Contexto"
        if self.tipo in {"MT", "TM"}:
            return "Tipo 0: Gramática Recursivamente Enumerable"
        return "Tipo 0: (desconocido)"

def clasificar_automata_json(texto_json: str) -> tuple[str, List[str]]:
    datos = json.loads(texto_json)
    aut = Automata(datos)
    t = aut.tipo_chomsky()
    tipo = aut.tipo

    expl: List[str] = []
    tipo_u = tipo.upper()

    if tipo_u in {"AFD", "DFA"}:
        expl.append("El modelo indicado es un autómata finito determinista.")
        expl.append("Los lenguajes reconocidos por AFD/DFA son exactamente los lenguajes regulares.")
        expl.append("Por equivalencia, existe una gramática regular que genera el mismo lenguaje.")
    elif tipo_u in {"AFND", "NFA"}:
        expl.append("El modelo indicado es un autómata finito no determinista.")
        expl.append("Todo AFND es equivalente a algún AFD, por lo que el lenguaje es regular.")
        expl.append("Por equivalencia, existe una gramática regular asociada al lenguaje reconocido.")
    elif tipo_u in {"AP", "APD", "PDA"}:
        expl.append("El modelo indicado es un autómata con pila.")
        expl.append("Los autómatas con pila reconocen exactamente los lenguajes libres de contexto.")
        expl.append("Por equivalencia, existe una gramática libre de contexto que genera el lenguaje.")
    elif tipo_u in {"MT", "TM"}:
        expl.append("El modelo indicado es una máquina de Turing.")
        expl.append("Las máquinas de Turing reconocen lenguajes recursivamente enumerables.")
        expl.append("Estos corresponden al Tipo 0 en la jerarquía de Chomsky.")
    else:
        expl.append("El campo 'tipo' del JSON no coincide con AFD, AFND, APD ni MT.")
        expl.append("No se pudo determinar con precisión el tipo de gramática asociado.")

    return t, expl
