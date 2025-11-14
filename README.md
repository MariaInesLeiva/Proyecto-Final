# Proyecto-Final
Proyecto final de lenguajes formales y autómatas. 
Universidad Rafael Landívar 
Facultad de Ingeniería 
Ingeniería en Informática y Sistemas 
Lenguajes formales y autómatas 
Docente: Ing. Julio Requena 










PROYECTO FINAL
Manual de usuario








 María Inés Leiva Casiano – 1089524

Guatemala, Ciudad de Guatemala, 13 de noviembre de 2025
Jerarquía de Chomsky
La Jerarquía de Chomsky es una clasificación formal de los lenguajes y las gramáticas según su poder expresivo y la complejidad computacional necesaria para reconocerlos. Esta jerarquía fue propuesta por Noam Chomsky en 1956 y constituye la base teórica de la lingüística formal, los compiladores y la teoría de autómatas. La jerarquía divide los lenguajes en cuatro tipos, del más restrictivo al más general.
La gramática regular o de tipo 3, es la simple dentro de la jerarquía, en donde describen lenguajes como cadenas binarias, patrones simples y reconocimiento de tokens. Se puede decir que su modelo equivalente son los autómatas finitos deterministas y no deterministas. El problema es que no pueden contar ni anidar símbolos.
Las gramáticas libres de contexto o de tipo 2, son las que describen la mayoría de estructuras sintácticas. Estos lenguajes describen paréntesis balanceados, árboles sintácticos de lenguajes de programación y estructuras anidadas. Su modelo equivalente son los autómatas de pila. Su limitación es que no pueden expresar dependencias múltiples.
Las gramáticas sensibles al contexto o de tipo 1, permiten reglas en donde el contexto no importa. Estos lenguajes deben conservar la estructura y tamaño, como la correspondencia múltiple y lenguajes donde el crecimiento está restringido por contexto. Su modelo equivalente son los autómatas linealmente acotados.
Las gramáticas irrestrictas o de tipo 0, son la clase más general porque no cuentan con restricciones. Los lenguajes que describen son todos los lenguajes recursivamente enumerarles y su modelo equivalente son las Máquinas de Turing. Su limitación es que el análisis no puede no terminar y algunos problemas son indecidibles.
Se puede decir que toda gramática regular es libre contexto y que toda libre de contexto, es sensible al contexto. Al ser sensible al contexto, es irrestricta. 
La jerarquía de Chomsky permite diseñar lenguajes de programación basados en GLC. También justifica el por qué los compiladores usan autómatas o pilas. Además, clasifican sistemas formales según su expresividad. Por último, permite comprender la potencia y límites de los modelos computacionales.





Manual de Usuario
Paso 1: debe iniciarse el programa con el siguiente comando “Python -m streamlit run main.py”.
 
Paso 2: ingresar la gramática que se desea analizar en el recuadro que dice “Ingrese la gramática”. Por ejemplo S -> aS|b
 
Paso 3: se le da clic al botón analizar que se encuentra justo abajo del recuadro donde se ingresa la gramática.
 
Paso 4: si se desea tener una explicación más detallada de la gramática, se puede dar clic al botón de modo explicativo para instrucciones más detalladas.
 
Paso 5: se puede descargar la imagen del grafo en PNG y SVG, para esto solo se da clic a los botones que indican que son de descarga.
  
Paso 6: se tiene la opción de descargar PDF en donde contiene la información de la gramática, para esto, solo se da clic al botón que lo indica
 
Paso 7: Si se desea realizar una conversión de un regex a una gramática, se ingresa el regex el espacio indicado y luego se le da clic al botón que dice convertir expresión regular.
 
Por ejemplo, usando “a*b”
  
 
Paso 8: se puede ingresar una gramática en formato Json, en el cual se puede analizar al darle clic al botón que dice clasificar autómata JSON.
 
Por ejemplo, utilizando este formato JSON: 
{
  "tipo": "AFD",
  "estados": ["q0", "q1"],
  "alfabeto": ["a", "b"],
  "inicial": "q0",
  "finales": ["q1"],
  "transiciones": {
    "(q0, a)": "q0",
    "(q0, b)": "q1"
  }
}
 
Paso 9: para el modo comparativo de gramática, se deben ingresar dos gramáticas a analizar en distintos recuadros en donde indican en donde se deben colocar.
 
Por ejemplo, si se utilizan dos gramáticas de este tipo:
Gramática 1: 
S -> a A | b
A -> a S | ε
Gramática 2:
S -> b | a A
A -> ε | a S

	 
Paso 10: para obtener gramáticas aleatorias, solo se debe dar clic al botón que dice “Generar gramática aleatoria” y aparecerá.
 
Por ejemplo:
 
Paso 11: si se desea realizar un quiz, se le da clic al botón que dice “Nueva pregunta” y aparecerá un cuestionario relacionado al tema.
 
Por ejemplo:
 
