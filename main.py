# -*- coding: utf-8 -*-
import streamlit as st
import random
from collections import deque
from graphviz import Digraph

from gramatica import analizar_gramatica
from clasificador import clasificar, explicar_detallado
from visualizador import graficar_gramatica, render_png_bytes, render_svg_bytes
from reportes import generar_pdf
from conversor import regex_a_afd, afd_a_gramatica_regular, glc_a_ap
from automatas import clasificar_automata_json

st.set_page_config(page_title="Chomsky Classifier AI — ProyectoF", layout="wide")

st.markdown("""
<style>

.stApp {
    background-color: #F5E7D3 !important;
}

textarea, .stTextArea textarea {
    background-color: #F8D7CC !important;
    border: 2px solid #8B5A2B !important;
    color: #3E2723 !important;
    border-radius: 8px !important;
}

input, .stTextInput input {
    background-color: #F8D7CC !important;
    border: 2px solid #8B5A2B !important;
    color: #3E2723 !important;
    border-radius: 8px !important;
}

.stButton>button {
    background-color: #F4B6A0 !important;
    border: 2px solid #8B5A2B !important;
    color: #3E2723 !important;
    border-radius: 10px !important;
    font-weight: bold !important;
}

.stButton>button:hover {
    background-color: #F7C4B2 !important;
    border-color: #6E3F1F !important;
    color: #3E2723 !important;
}

</style>
""", unsafe_allow_html=True)


def gramaticas_iguales(g1, g2):
    if g1.inicial != g2.inicial:
        return False
    def reglas_a_set(g):
        conjunto = set()
        for A, alts in g.reglas.items():
            for rhs in alts:
                conjunto.add((A, tuple(rhs)))
        return conjunto
    return reglas_a_set(g1) == reglas_a_set(g2)


def generar_cadenas(gramatica, max_len=4, max_deriv=6):
    nts = set(gramatica.no_terminales())
    producciones = gramatica.reglas
    resultados = set()
    cola = deque()
    cola.append(([gramatica.inicial], 0))
    vistos = set()
    while cola:
        forma, pasos = cola.popleft()
        clave = (tuple(forma), pasos)
        if clave in vistos:
            continue
        vistos.add(clave)
        contiene_nt = any(s in nts for s in forma)
        if not contiene_nt:
            w = "".join(forma)
            if len(w) <= max_len:
                resultados.add(w)
            continue
        if pasos >= max_deriv:
            continue
        for i, s in enumerate(forma):
            if s in nts:
                for rhs in producciones.get(s, []):
                    nueva = forma[:i] + rhs + forma[i+1:]
                    terminales = [x for x in nueva if x not in nts]
                    if len("".join(terminales)) <= max_len:
                        cola.append((nueva, pasos + 1))
                break
    return resultados


def gramaticas_equivalentes(g1, g2):
    l1 = generar_cadenas(g1)
    l2 = generar_cadenas(g2)
    return l1 == l2


def generar_gramatica_aleatoria():
    nts_todos = ["S", "A", "B", "C"]
    terms_todos = ["a", "b", "c"]
    num_nt = random.randint(1, 3)
    nts = nts_todos[:num_nt]
    inicial = "S"
    reglas = {}
    for A in nts:
        num_alts = random.randint(1, 3)
        alternativas = []
        for _ in range(num_alts):
            if random.random() < 0.2 and A == inicial:
                alternativas.append("ε")
                continue
            largo = random.choice([1, 2])
            rhs_simbolos = []
            for _ in range(largo):
                if random.random() < 0.6:
                    rhs_simbolos.append(random.choice(terms_todos))
                else:
                    rhs_simbolos.append(random.choice(nts))
            alternativas.append(" ".join(rhs_simbolos))
        reglas[A] = alternativas
    lineas = []
    for A in nts:
        alts = reglas[A]
        linea = A + " -> " + " | ".join(alts)
        lineas.append(linea)
    return "\n".join(lineas)


def construir_arbol_rec(gramatica, simbolo, profundidad, max_profundidad):
    nts = set(gramatica.no_terminales())
    if profundidad > max_profundidad:
        return None
    if simbolo not in nts or simbolo in {"ε"}:
        return {"label": simbolo, "children": []}
    prods = gramatica.reglas.get(simbolo, [])
    if not prods:
        return {"label": simbolo, "children": []}
    producciones = list(prods)
    random.shuffle(producciones)
    for rhs in producciones:
        if len(rhs) == 0:
            return {"label": simbolo, "children": [{"label": "ε", "children": []}]}
        hijos = []
        ok = True
        for s in rhs:
            sub = construir_arbol_rec(gramatica, s, profundidad + 1, max_profundidad)
            if sub is None:
                ok = False
                break
            hijos.append(sub)
        if ok:
            return {"label": simbolo, "children": hijos}
    return None


def construir_arbol_derivacion(gramatica, max_profundidad=5):
    raiz = construir_arbol_rec(gramatica, gramatica.inicial, 0, max_profundidad)
    return raiz


def arbol_derivacion_a_graphviz(arbol):
    g = Digraph("Derivacion")
    contador = {"n": 0}
    def agregar(nodo, padre_id=None):
        nid = f"n{contador['n']}"
        contador["n"] += 1
        g.node(nid, nodo["label"])
        if padre_id is not None:
            g.edge(padre_id, nid)
        for h in nodo["children"]:
            agregar(h, nid)
    agregar(arbol)
    return g


st.title("Clasificador de Gramáticas de Chomsky")
st.subheader("Ingrese la gramática")

texto = st.text_area("", height=200)

modo_explicativo = st.checkbox("Modo explicativo")

if st.button("Clasificar"):
    try:
        G = analizar_gramatica(texto)
        if modo_explicativo:
            tipo, explicacion = explicar_detallado(G)
        else:
            tipo, explicacion = clasificar(G)
        st.success(tipo)
        with st.expander("Explicación"):
            for linea in explicacion:
                st.markdown(f"- {linea}")
        png_bytes = None
        svg_bytes = None
        try:
            dot = graficar_gramatica(G)
            st.subheader("Diagrama de la gramática")
            st.graphviz_chart(dot.source)
            png_bytes = render_png_bytes(dot)
            svg_bytes = render_svg_bytes(dot)
            c1, c2 = st.columns(2)
            with c1:
                st.download_button(label="Descargar PNG", data=png_bytes, file_name="diagrama.png", mime="image/png")
            with c2:
                st.download_button(label="Descargar SVG", data=svg_bytes, file_name="diagrama.svg", mime="image/svg+xml")
        except:
            st.info("No se generó diagrama de la gramática.")
        try:
            arbol = construir_arbol_derivacion(G)
            if arbol is not None:
                g_tree = arbol_derivacion_a_graphviz(arbol)
                st.subheader("Árbol de derivación de ejemplo")
                st.graphviz_chart(g_tree.source)
            else:
                st.info("No se pudo construir un árbol de derivación con la profundidad máxima permitida.")
        except:
            st.info("No se pudo construir el árbol de derivación.")
        pdf_bytes = generar_pdf(texto, tipo, explicacion, png_bytes)
        st.download_button(label="Descargar PDF", data=pdf_bytes, file_name="reporte.pdf", mime="application/pdf")
    except Exception as e:
        st.error(str(e))


st.header("Conversor")

st.subheader("Expresión regular → AFD → Gramática regular → Autómata de pila")

regex_usuario = st.text_input("")

if st.button("Convertir expresión regular"):
    try:
        afd = regex_a_afd(regex_usuario)
        st.markdown("AFD generado:")
        st.code(afd.como_texto())
        gram_str = afd_a_gramatica_regular(afd)
        st.markdown("Gramática regular generada:")
        st.code(gram_str)
        try:
            G_from_regex = analizar_gramatica(gram_str)
            ap_from_regex = glc_a_ap(G_from_regex)
            st.markdown("Autómata de pila equivalente:")
            st.code(ap_from_regex.como_texto())
        except Exception as e:
            st.warning(f"No se pudo construir el AP: {e}")
    except Exception as e:
        st.error(str(e))


st.header("Autómata en JSON")

json_auto = st.text_area("Pegue aquí el autómata en formato JSON", height=200, key="json_auto")

if st.button("Clasificar autómata JSON"):
    try:
        tipo_a, expl_a = clasificar_automata_json(json_auto)
        st.success(tipo_a)
        with st.expander("Explicación autómata"):
            for linea in expl_a:
                st.markdown(f"- {linea}")
    except Exception as e:
        st.error(str(e))


st.header("Modo comparativo de gramáticas")

gram1_texto = st.text_area("Gramática 1", height=150, key="gram1")
gram2_texto = st.text_area("Gramática 2", height=150, key="gram2")

if st.button("Comparar gramáticas"):
    try:
        G1 = analizar_gramatica(gram1_texto)
        G2 = analizar_gramatica(gram2_texto)
        if gramaticas_iguales(G1, G2):
            st.success("Resultado: IGUALES.")
        else:
            if gramaticas_equivalentes(G1, G2):
                st.info("Resultado: EQUIVALENTES.")
            else:
                st.error("Resultado: NO IGUALES.")
    except Exception as e:
        st.error(str(e))


st.header("Generador de gramáticas aleatorias")

if st.button("Generar gramática aleatoria"):
    gram_rand = generar_gramatica_aleatoria()
    st.code(gram_rand)


st.header("Modo Quiz")

preguntas = [
    {
        "pregunta": "¿Qué tipo de gramática corresponde a los autómatas finitos?",
        "opciones": ["Tipo 0", "Tipo 1", "Tipo 2", "Tipo 3"],
        "respuesta": "Tipo 3",
        "explicacion": "Los autómatas finitos reconocen lenguajes regulares."
    },
    {
        "pregunta": "¿Qué modelo reconoce lenguajes libres de contexto?",
        "opciones": ["AFD", "AP", "MT", "AFND"],
        "respuesta": "AP",
        "explicacion": "Los autómatas de pila reconocen lenguajes libres de contexto."
    }
]

if "quiz_idx" not in st.session_state:
    st.session_state.quiz_idx = None
    st.session_state.quiz_respuesta = None

if st.button("Nueva pregunta"):
    st.session_state.quiz_idx = random.randrange(len(preguntas))
    st.session_state.quiz_respuesta = None
    if "quiz_radio" in st.session_state:
        del st.session_state["quiz_radio"]

if st.session_state.quiz_idx is not None:
    q = preguntas[st.session_state.quiz_idx]
    seleccion = st.radio(q["pregunta"], q["opciones"], key="quiz_radio")
    if st.button("Verificar respuesta"):
        st.session_state.quiz_respuesta = seleccion
    if st.session_state.quiz_respuesta is not None:
        if st.session_state.quiz_respuesta == q["respuesta"]:
            st.success("Correcto. " + q["explicacion"])
        else:
            st.error("Incorrecto. " + q["explicacion"] + " La respuesta correcta es: " + q["respuesta"])
