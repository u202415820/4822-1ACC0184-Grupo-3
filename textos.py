# Textos explicativos de la app, para que la entienda alguien sin formación en biología o en algoritmos.
# Fuentes: STRING v12.5 (Szklarczyk et al., 2025), catálogo de la OMS (2021), Comas et al. (2012),
# Billows et al. (2024) y NTS N° 221-MINSA/DGIESP-2024.

# ---------------------------------------------------------------- Tipos de evidencia de STRING
# (columna del archivo detallado, nombre, qué significa)
CANALES = [
  ("experimental", "Experimentos", "se midió en laboratorio que las dos proteínas se unen o actúan juntas"),
  ("database", "Bases de datos curadas", "ya figuran juntas en rutas metabólicas o complejos conocidos (por ejemplo, KEGG)"),
  ("textmining", "Artículos científicos", "aparecen mencionadas juntas en muchos artículos"),
  ("coexpression", "Coexpresión", "sus genes se activan y se apagan al mismo tiempo"),
  ("neighborhood", "Vecindad genómica", "sus genes están uno al lado del otro en el genoma de muchas bacterias"),
  ("fusion", "Fusión de genes", "en otros organismos sus genes aparecen unidos en uno solo"),
  ("cooccurence", "Coocurrencia", "los organismos que tienen una casi siempre tienen la otra"),
]

# ---------------------------------------------------------------- Glosario general
LINEA_GLOSARIO = ("<b>Círculo</b> = proteína · <b>línea</b> = asociación funcional entre dos proteínas · "
                  "<b>puntaje</b> 0–1000 = probabilidad de que la asociación sea real (999 = 99,9 %) · "
                  "<b>ruta</b> = cadena de asociaciones")

COMO_LEER = """
**Proteína (círculo).** Cada círculo es una proteína de *Mycobacterium tuberculosis* H37Rv, la bacteria que causa la tuberculosis. Su nombre corto (rpoB, katG…) es el de su gen.

**Interacción (línea).** Una línea une dos proteínas que la base de datos STRING considera **funcionalmente asociadas**: participan en un mismo proceso de la célula, por ejemplo porque forman juntas una enzima o porque una prepara lo que usa la otra. No siempre significa que se toquen físicamente.

**Puntaje (0 a 1000).** Qué tan seguro está STRING de que esa asociación es real. Combina hasta 7 tipos de evidencia (experimentos, bases de datos, artículos científicos, coexpresión, vecindad en el genoma, fusión de genes y coocurrencia) y está calibrado como una probabilidad: **999 equivale a 99,9 %** y 700 a 70 %.

**Umbral.** Solo se usan las interacciones con puntaje mayor o igual al umbral. Con 700, que STRING considera *confianza alta*, quedan 3 802 proteínas y 28 739 interacciones.

**Diana de un fármaco.** La proteína que el fármaco bloquea. Por ejemplo, la rifampicina bloquea rpoB.

**Proteína de resistencia.** Una proteína cuyos cambios (mutaciones) la OMS asocia a que un fármaco deje de funcionar.

**Ruta.** Una cadena de interacciones que une dos proteínas. Su **confianza** es el producto de los puntajes de sus interacciones: es la probabilidad de que todas las asociaciones de la cadena sean reales.

*Fuentes: STRING v12.5 (Szklarczyk et al., 2025); catálogo de mutaciones de la OMS (2021); NTS N° 221-MINSA/DGIESP-2024.*
"""

# ---------------------------------------------------------------- Una línea por pestaña (siempre visible)
INTRO = {
  "explorar": "Elige una proteína para ver con qué otras proteínas está asociada, qué tan confiable es cada asociación "
              "y qué papel tiene frente a los fármacos.",
  "rutas": "Busca las cadenas de asociaciones que unen la diana de un fármaco con una proteína de resistencia, "
           "y qué proteínas aparecen en medio de muchas de ellas.",
  "tratamiento": "Simula qué pasa con esas cadenas cuando se aplica un esquema de tratamiento de la norma del MINSA: "
                 "se quitan de la red las proteínas que bloquean sus fármacos.",
  "componentes": "Muestra los grupos de proteínas que están conectados entre sí pero aislados del resto de la red.",
}

# ---------------------------------------------------------------- ¿Qué significa? (plegable)
SIGNIFICA = {
  "explorar": """
**Las vecinas de una proteína** son las proteínas con las que comparte algún proceso de la célula. Por ejemplo, rpoB forma junto con rpoA, rpoC y rpoZ la **ARN polimerasa**, la enzima que copia el ADN en ARN; por eso esas interacciones tienen puntaje 999.

**Muchas vecinas** (rpoB tiene 160) indican que la proteína participa en procesos centrales: si se bloquea, el efecto puede llegar a muchas otras.

**Nivel 2** muestra también las proteínas que se conectan con ella a través de una vecina. Se calcula con un **BFS** (búsqueda en anchura), que recorre la red por niveles.

**Esqueleto (MST).** La red completa tiene demasiadas líneas para leerla. El árbol de expansión mínima, calculado con **Kruskal**, deja solo las interacciones más confiables que hacen falta para mantener todo conectado: 3 756 de 28 739.
""",
  "rutas": """
**Qué es una ruta.** Una ruta de rpoB a katG es una cadena de asociaciones funcionales entre el proceso que bloquea la rifampicina (la transcripción) y una proteína relacionada con la resistencia a isoniazida. **No es un camino por el que viaje una sustancia**: indica que esos procesos están conectados dentro de la célula.

**Por qué importa.** Cuando un fármaco o una mutación afecta a una proteína, la bacteria puede **compensar** esa pérdida a través de proteínas asociadas. Está documentado en esta misma red: mutaciones en rpoA y rpoC compensan el costo que tiene para la bacteria ser resistente a rifampicina (Comas et al., 2012), y el aumento de ahpC compensa la pérdida de katG en cepas resistentes a isoniazida (Billows et al., 2024).

**Proteína intermedia frecuente.** Si una proteína aparece en muchas rutas (como rpsL, en 34 de 45), está en el cruce de muchas cadenas entre los dos procesos. Por eso la proponemos como **candidata para investigar**. Es una hipótesis a partir de la red, no un mecanismo demostrado.

**Ruta más confiable (UCS).** La cadena con la mayor probabilidad de que todas sus asociaciones sean reales.

**Rutas encontradas (backtracking).** Todas las cadenas cortas (hasta L interacciones) con confianza alta. Las rutas más largas o con puntajes bajos son evidencia más débil; por eso se limitan.

**Caminos independientes (Ford-Fulkerson).** Cuántas cadenas distintas, que no comparten ninguna interacción, unen las dos proteínas. Mientras más haya, más **redundante** es la conexión: bloquear una sola no basta para cortarla.
""",
  "tratamiento": """
**Qué simula.** Un esquema combina varios fármacos y cada uno bloquea su proteína diana. La simulación **quita esas proteínas de la red** y vuelve a buscar las rutas entre el origen y el destino.

**Cómo leer el resultado.** Las rutas que quedan son cadenas de asociación que **no pasan por ninguna proteína atacada** por el esquema. Si una intermedia frecuente (como rpsL) sigue presente, el esquema no toca ese punto de cruce. Si los caminos independientes bajan, el esquema reduce la redundancia de la conexión.

**Límites.** Es una simulación sobre la estructura de la red: no considera dosis, las mutaciones de cada paciente ni la respuesta clínica. **No sirve para elegir un tratamiento**; los esquemas se toman tal cual de la NTS N° 221-MINSA/DGIESP-2024 y el tratamiento lo indica siempre el médico.
""",
  "componentes": """
**Qué es una componente conexa.** Un grupo de proteínas en el que se puede ir de cualquiera a cualquiera siguiendo interacciones, pero sin ninguna interacción con proteínas fuera del grupo.

**La componente principal** reúne el 97 % de las proteínas: es la red funcional integrada de la célula. Ahí están todas las dianas y proteínas de resistencia, y ahí ocurren todas las rutas de las otras pestañas.

**Las componentes pequeñas** suelen ser genes vecinos en el genoma que se transcriben juntos (**operones**) o familias de proteínas parecidas (PE/PPE). Que estén aisladas no significa que no interactúen con nada: sus asociaciones con el resto tienen un puntaje menor al umbral.

**Por qué usamos umbral 700.** Con 900 la red se rompe en 274 componentes y se pierden conexiones reales; con 400 casi todo queda unido (6 componentes), pero con muchas asociaciones dudosas.

**Cómo se calculan.** Con **BFS**: cada recorrido desde una proteína no visitada encuentra una componente completa. Y con **UFDS**: se unen los conjuntos de cada par de proteínas que interactúan; las que terminan con la misma raíz forman una componente. Los dos métodos deben dar el mismo número, y lo dan.
""",
}
