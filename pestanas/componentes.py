# Pestaña 4 · Componentes: los grupos de proteínas conectadas entre sí y aislados del resto.
# Se calculan de dos formas (BFS y UFDS) y deben dar lo mismo.

import re

import streamlit as st

import datos as d
import fuentes as f
import interfaz as ui

PALETA = ["#2a78d6", "#1baf7a", "#8e44ad", "#d4a017", "#c0392b", "#16a2b8", "#7f8c2d", "#d35400"]


def posible_operon(proteinas):
  """True si todas son genes Rv con números consecutivos (vecinos en el genoma)."""
  numeros = []
  for p in proteinas:
    m = re.fullmatch(r"Rv(\d{4})[cA-B]?", p)
    if not m:
      return False
    numeros.append(int(m.group(1)))
  return max(numeros) - min(numeros) <= len(numeros)


def nombre_comp(i, c):
  return f"Componente {i + 1}{' (la principal)' if i == 0 else ''}: {ui.miles(len(c))} proteínas"


def mostrar(red, umbral):
  grafo = red["grafo"]
  comps = red["lista_componentes"]
  desc = d.descripciones()
  principal = comps[0]
  chicas = comps[1:]
  ui.intro("componentes")
  centro, lateral = ui.columnas(719)
  izq = der = lateral

  # ---------------------------------------------------------------- Controles y resumen
  with izq:
    with st.container(border=True):
      ui.cabecera("Componentes conexas")
      opciones = list(range(len(comps)))
      i = st.selectbox("Ver el detalle de la componente", opciones, index=1 if len(comps) > 1 else 0,
                       format_func=lambda k: nombre_comp(k, comps[k]),
                       help="Numeradas de la más grande a la más chica. Entre las del mismo tamaño el orden no significa nada")
      st.metric("Componentes", len(comps))
      tam = {}
      for c in chicas:
        tam[len(c)] = tam.get(len(c), 0) + 1
      filas = [["Principal", ui.miles(len(principal)), 1]] + [[f"De {k} proteínas", k, n] for k, n in sorted(tam.items())]
      ui.tabla(["Tamaño", "Proteínas", "Cuántas"], filas, numericas=(1, 2))
      ui.html(f"<div class='nota'>BFS y UFDS encuentran las mismas {len(comps)} componentes "
              f"(UFDS: {red['componentes_ufds']}).</div>")

  # ---------------------------------------------------------------- Grafo de componentes
  with centro:
    with st.container(border=True):
      ui.cabecera(f"Las {len(comps)} componentes con umbral {umbral}",
                  f"principal resumida en un nodo · {len(chicas)} pequeñas completas")
      ui.html("<div class='nota'>Cada color es una componente: proteínas unidas entre sí por interacciones con "
              f"puntaje ≥ {umbral}, pero sin ninguna con el resto. La componente principal tiene "
              f"{ui.miles(len(principal))} proteínas y se dibuja como un solo nodo; su estructura se ve en Explorar.</div>")
      etiqueta_principal = f"Principal ({ui.miles(len(principal))})"
      nodos, aristas, colores, tamanos, etiquetas = [etiqueta_principal], [], {}, {}, {etiqueta_principal}
      colores[etiqueta_principal] = "#52606d"
      tamanos[etiqueta_principal] = 45
      for k, c in enumerate(chicas, start=1):
        color = PALETA[k % len(PALETA)]
        for u in c:
          nodos.append(u)
          colores[u] = color
          tamanos[u] = 14 if k == i else 7
          if k == i:
            etiquetas.add(u)
          for v in grafo[u]:
            if u < v:
              aristas.append((u, v))
      if i == 0:
        tamanos[etiqueta_principal] = 60
      ui.dibujar(nodos, aristas, colores, etiquetas, tamanos, alto=560)
      ui.leyenda([("#52606d", "Componente principal (resumida)", "punto"),
                  (ui.AZUL, "Componentes pequeñas: un color cada una", "punto")])

  # ---------------------------------------------------------------- Detalle de la componente elegida
  with der:
    with st.container(border=True):
      c = comps[i]
      ui.cabecera(f"Componente {i + 1}")
      if i == 0:
        ui.html(f"<div class='dato'>{ui.miles(len(c))} proteínas</div>"
                f"<div class='nota'>{ui.coma(100 * len(c) / len(grafo), 1)} % de la red. Aquí están todas las "
                "dianas de los fármacos y las proteínas de resistencia, así que todas las rutas de las otras "
                "pestañas ocurren dentro de esta componente.</div>")
        hubs = sorted(c, key=lambda v: -len(grafo[v]))[:8]
        ui.tabla(["Más conectadas", "Interacciones"], [[v, len(grafo[v])] for v in hubs], numericas=(1,))
      else:
        ui.html(f"<div class='dato'>{len(c)} proteínas</div>")
        if posible_operon(c):
          ui.html("<div class='nota'><b>Genes vecinos en el genoma</b> (números Rv consecutivos): probablemente "
                  "forman un operón, es decir, se transcriben juntos. Por eso STRING los asocia, sobre todo por "
                  "vecindad genómica.</div>")
        ui.tabla(["Proteína", "Función (STRING)"], [[v, ui.funcion_corta(desc.get(v, ""), 300)] for v in sorted(c)])
        internas = sorted({(min(u, v), max(u, v)) for u in c for v in grafo[u]}, key=lambda e: -red["peso"][e])
        ui.tabla(["Interacción", "Puntaje"], [[f"{u} – {v}", red["peso"][(u, v)]] for u, v in internas[:8]],
                 numericas=(1,))
        ui.html(f"<div class='nota'>No tienen ninguna interacción con puntaje ≥ {umbral} con la componente principal: "
                "con un umbral más bajo podrían unirse a ella.</div>")

  ui.explicacion("componentes")

  with st.expander("Algoritmo y costo", expanded=True):
    ui.tabla(["Algoritmo", "Cómo encuentra las componentes", "Complejidad", "Tiempo"], [
      ["BFS desde cada proteína no visitada", "Cada recorrido alcanza una componente completa",
       "O(|V| + |E|)", ui.duracion(red["t_comp_bfs"])],
      ["UFDS (Quick-Union con unión por rango)", "Une cada par que interactúa; misma raíz = misma componente",
       "O(|E| log |V|)", ui.duracion(red["t_comp_ufds"])],
    ], numericas=(3,))
