# -*- coding: utf-8 -*-
from __future__ import annotations
from typing import Dict, Set, Tuple
from pyformlang.regular_expression import Regex
from pyformlang.finite_automaton import DeterministicFiniteAutomaton

from gramatica import Gramatica
from automatas import AFD, AP


def regex_a_afd(regex: str) -> AFD:
    re_obj = Regex(regex)
    afd_py: DeterministicFiniteAutomaton = re_obj.to_epsilon_nfa().to_deterministic()

    trans_dict = afd_py.to_dict()

    estados = {str(s) for s in afd_py.states}
    finales = {str(s) for s in afd_py.final_states}
    inicial = str(afd_py.start_state)

    alfabeto: Set[str] = set()
    trans: Dict[Tuple[str, str], str] = {}

    for estado, salidas in trans_dict.items():
        for simbolo, destinos in salidas.items():
            alfabeto.add(str(simbolo))
            if isinstance(destinos, set):
                if not destinos:
                    continue
                destino = next(iter(destinos))
            else:
                destino = destinos
            trans[(str(estado), str(simbolo))] = str(destino)

    return AFD(
        estados=estados,
        alfabeto=alfabeto,
        transiciones=trans,
        inicial=inicial,
        finales=finales
    )


def afd_a_gramatica_regular(afd: AFD) -> str:
    estado_a_nt = {q: f"A_{q}" for q in sorted(afd.estados)}
    inicial = estado_a_nt[afd.inicial]

    lineas = []
    lineas.append(f"S0 -> {inicial}")

    for (q, a), p in sorted(afd.transiciones.items()):
        nt_q = estado_a_nt[q]
        nt_p = estado_a_nt[p]
        lineas.append(f"{nt_q} -> {a} {nt_p}")

    for f in afd.finales:
        nt_f = estado_a_nt[f]
        lineas.append(f"{nt_f} -> ε")

    return "\n".join(lineas)


def glc_a_ap(gramatica: Gramatica) -> AP:
    nts = set(gramatica.no_terminales())
    terms = set(gramatica.terminales())

    q0 = "q0"
    q = "q"
    qf = "qf"

    estados: Set[str] = {q0, q, qf}
    inicial = q0
    fondo = "Z0"
    inicial_pila = fondo
    finales: Set[str] = {qf}

    trans: Dict[Tuple[str, str, str], Set[Tuple[str, str]]] = {}

    def add(e: str, a: str, X: str, p: str, gamma: str) -> None:
        trans.setdefault((e, a, X), set()).add((p, gamma))

    add(q0, "ε", fondo, q, gramatica.inicial + fondo)

    for A, alts in gramatica.reglas.items():
        for rhs in alts:
            if len(rhs) == 0:
                add(q, "ε", A, q, "ε")
            else:
                alpha = "".join(rhs)[::-1]
                add(q, "ε", A, q, alpha)

    for a in terms:
        add(q, a, a, q, "ε")

    add(q, "ε", fondo, qf, fondo)

    alfabeto_entrada = set(terms)
    alfabeto_pila = nts.union(terms).union({fondo})

    return AP(
        estados=estados,
        alfabeto_entrada=alfabeto_entrada,
        alfabeto_pila=alfabeto_pila,
        transiciones=trans,
        inicial=inicial,
        inicial_pila=inicial_pila,
        finales=finales
    )
