# -*- coding: utf-8 -*-
"""Visualización de gramáticas regulares con Graphviz.

Incluye:
- graficar_gramatica(Gramatica) -> Digraph   : construye el grafo de la gramática
- render_png_bytes(Digraph) -> bytes         : devuelve PNG en bytes
- render_svg_bytes(Digraph) -> bytes         : devuelve SVG en bytes

Requiere tener Graphviz instalado (el ejecutable `dot` en el PATH).
"""
from __future__ import annotations
from graphviz import Digraph
from gramatica import Gramatica


def graficar_gramatica(gramatica: Gramatica) -> Digraph:
    """
    Construye un grafo de transición estilo regular-derecha-lineal:
      - Cada no terminal es un nodo circular.
      - Un nodo 'ACCEPT' (doble círculo) representa aceptación.
      - A -> ε  se dibuja como arista A -> ACCEPT (ε).
      - A -> aB se dibuja como A -a-> B (si hay varios terminales, etiqueta compuesta).
      - A -> a  se dibuja como A -a-> ACCEPT.
    """
    g = Digraph('G', format='png')
    nts = gramatica.no_terminales()

    # Set graph background color
    g.attr(bgcolor='beige')

    # Nodos: no terminales
    for A in nts:
        g.node(A, shape='circle', style='filled', fillcolor='peachpuff', color='saddlebrown', fontcolor='saddlebrown')

    # Nodo de aceptación
    g.node('⟂', shape='doublecircle', label='ACCEPT', style='filled', fillcolor='peachpuff', color='saddlebrown', fontcolor='saddlebrown')

    # Aristas según producciones
    for A, alts in gramatica.reglas.items():
        for rhs in alts:
            if len(rhs) == 0:
                # ε
                g.edge(A, '⟂', label='ε', color='saddlebrown', fontcolor='saddlebrown')
            else:
                # Si el último símbolo es NT, asumimos forma ... a B
                if rhs[-1] in nts:
                    etiqueta = ' '.join(rhs[:-1]) if rhs[:-1] else 'ε'
                    g.edge(A, rhs[-1], label=etiqueta, color='saddlebrown', fontcolor='saddlebrown')
                else:
                    # Solo terminales → aceptación
                    etiqueta = ' '.join(rhs)
                    g.edge(A, '⟂', label=etiqueta, color='saddlebrown', fontcolor='saddlebrown')

    return g


def render_png_bytes(dot: Digraph) -> bytes:
    """Renderiza el grafo a PNG y devuelve los bytes (usa Graphviz `dot`)."""
    return dot.pipe(format='png')


def render_svg_bytes(dot: Digraph) -> bytes:
    """Renderiza el grafo a SVG y devuelve los bytes."""
    return dot.pipe(format='svg')