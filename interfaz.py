# Piezas visuales que usan todas las pestañas: colores, estilo, tablas, leyendas y el dibujo del grafo.

import json
import re
import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

import algoritmos as a
import datos as d
import textos as t

# ---------------------------------------------------------------- Colores
NARANJA = "#eb6834"   # proteína elegida, origen y dianas
AZUL = "#2a78d6"      # nivel 1 / intermedias
VERDE = "#1baf7a"     # nivel 2
MORADO = "#8e44ad"    # proteínas de resistencia (destino)
ROJO = "#c0392b"      # bloqueadas por un esquema
GRIS = "#9aa5b1"      # resto
RESALTE = "#1f2933"   # interacción bajo el mouse

ESTILO = """
<style>
html, body, .stApp, .stMarkdown, button, input, select, textarea, table { font-family: Arial, Helvetica, sans-serif; }
.block-container { padding-top: 0.8rem; padding-bottom: 1rem; padding-left: 2rem; padding-right: 2rem; max-width: 100%; }
header[data-testid="stHeader"] { display: none; }
.barra { background: #1f2a37; color: #e4e9ee; padding: 12px 20px; border-radius: 4px; display: flex;
         justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 8px; }
.barra b { font-size: 18px; letter-spacing: .02em; }
.barra span { color: #aab6c3; font-size: 13px; }
.cifras { display: flex; flex-wrap: wrap; gap: 26px; font-size: 13px; color: #3e4c59; padding: 8px 4px; }
.ph { font-size: 11px; font-weight: bold; letter-spacing: .08em; text-transform: uppercase; color: #52606d;
      border-bottom: 1px solid #cfd6dd; padding-bottom: 6px; margin-bottom: 8px; display: flex;
      justify-content: space-between; flex-wrap: wrap; gap: 6px; }
.ph i { font-style: normal; text-transform: none; letter-spacing: 0; }
.leyenda { display: flex; flex-wrap: wrap; gap: 16px; font-size: 12px; color: #3e4c59; padding-top: 6px; }
.punto { width: 12px; height: 12px; border-radius: 50%; display: inline-block; vertical-align: -1px; margin-right: 5px; }
.pill { display: inline-block; padding: 2px 9px; border-radius: 999px; color: #fff; font-size: 13px; margin: 2px 0; }
.chip { display: inline-block; padding: 3px 8px; border-radius: 3px; background: #fbe3e0; color: #9b2c1f;
        border: 1px solid #f0b4ab; font-size: 12px; margin: 0 4px 4px 0; }
.dato { font-size: 24px; font-weight: bold; color: #1f2933; }
.nota { font-size: 12px; color: #52606d; line-height: 1.45; }
.barra-h { height: 12px; background: #2a78d6; border-radius: 2px; display: inline-block; vertical-align: middle; }
table.t { border-collapse: collapse; width: 100%; font-size: 13px; background: #fff; }
table.t td, table.t th { padding: 6px 9px; border-bottom: 1px solid #e1e6eb; text-align: left; }
table.t th { font-size: 11px; color: #52606d; background: #eef1f4; }
table.t td.n, table.t th.n { text-align: right; font-variant-numeric: tabular-nums; }
.aviso { background: #fff7e0; border: 1px solid #e8cf8a; border-radius: 4px; padding: 9px 12px;
         font-size: 12.5px; color: #6b4e00; margin-top: 10px; }
</style>
"""


def aplicar_estilo():
  st.markdown(ESTILO, unsafe_allow_html=True)


def html(texto):
  st.markdown(texto, unsafe_allow_html=True)


def cabecera(titulo, detalle=""):
  html(f"<div class='ph'><span>{titulo}</span><i>{detalle}</i></div>")


def miles(n):
  return f"{n:,}".replace(",", " ")


def coma(x, d=3):
  return f"{x:.{d}f}".replace(".", ",")


def duracion(segundos):
  if segundos < 1:
    return coma(segundos * 1000, 2) + " ms"
  return coma(segundos, 2) + " s"


def tabla(columnas, filas, numericas=()):
  """Tabla HTML simple. numericas = índices de las columnas alineadas a la derecha."""
  cab = "".join(f"<th class='{'n' if i in numericas else ''}'>{c}</th>" for i, c in enumerate(columnas))
  cuerpo = ""
  for fila in filas:
    cuerpo += "<tr>" + "".join(f"<td class='{'n' if i in numericas else ''}'>{c}</td>" for i, c in enumerate(fila)) + "</tr>"
  html(f"<table class='t'><thead><tr>{cab}</tr></thead><tbody>{cuerpo}</tbody></table>")


def leyenda(items):
  """items: lista de (color, texto, forma) con forma 'punto', 'linea' o 'guion'."""
  partes = []
  for color, texto, forma in items:
    if forma == "punto":
      partes.append(f"<span><span class='punto' style='background:{color}'></span>{texto}</span>")
    elif forma == "linea":
      partes.append(f"<span><span style='display:inline-block;width:22px;height:4px;background:{color};vertical-align:3px;margin-right:5px'></span>{texto}</span>")
    else:
      partes.append(f"<span><span style='display:inline-block;width:22px;border-top:2px dashed {color};vertical-align:3px;margin-right:5px'></span>{texto}</span>")
  html("<div class='leyenda'>" + "".join(partes) + "</div>")


def pills(ruta, s, t):
  partes = []
  for p in ruta:
    color = NARANJA if p == s else MORADO if p == t else AZUL
    partes.append(f"<span class='pill' style='background:{color}'>{p}</span>")
  return " → ".join(partes)


# ---------------------------------------------------------------- Dibujo interactivo (pyvis)
def texto_nodo(u):
  """Tooltip de una proteína: qué es y qué papel tiene."""
  if u not in a.grafo:
    return u
  return f"{u} · {funcion_corta(d.descripciones().get(u, ''))} · {d.rol_de(u)} · {len(a.grafo[u])} interacciones"


def texto_arista(u, v):
  """Tooltip de una interacción: puntaje, qué significa y en qué evidencia se apoya."""
  p = a.peso[(u, v)]
  texto = f"{u} – {v} · puntaje {p}: {coma(p / 10, 1)} % de probabilidad de que la asociación sea real"
  ev = d.evidencia(u, v)
  if ev:
    fuertes = sorted(((x, nombre) for x, (_, nombre, _) in zip(ev, t.CANALES) if x > 0), reverse=True)
    texto += " · Evidencia: " + ", ".join(f"{nombre} {coma(x / 1000, 2)}" for x, nombre in fuertes[:4])
  return texto


def intro(clave):
  """Una línea, siempre visible, que dice para qué sirve la pestaña."""
  html(f"<div style='font-size:14px;color:#1f2933;margin:2px 0 8px'>{t.INTRO[clave]}</div>")


def explicacion(clave):
  """Explicación plegable para no especialistas."""
  with st.expander("¿Qué significa? Explicación para no especialistas"):
    st.markdown(t.SIGNIFICA[clave])



# ---------------------------------------------------------------- Panel de información dentro del grafo
PANEL_CSS = """
<style>
  .card { display: flex; flex-direction: row; border: none !important; }
  #mynetwork { flex: 1; width: auto !important; }
  #lado { width: 300px; flex: none; display: flex; flex-direction: column; border: 1px solid #cfd6dd;
          border-left: 3px solid #eb6834; background: #fbfcfd; box-sizing: border-box; }
  #buscador { padding: 8px 10px; border-bottom: 1px solid #e4e7eb; font-family: Arial, Helvetica, sans-serif; }
  #buscador input { width: 100%; box-sizing: border-box; padding: 6px 8px; font-size: 13px;
                    border: 1px solid #cfd6dd; border-radius: 4px; font-family: inherit; }
  #buscador input:focus { outline: 2px solid #eb6834; border-color: #eb6834; }
  #buscador .aviso { font-size: 11px; color: #c0392b; margin-top: 4px; min-height: 0; }
  #panel { flex: 1; box-sizing: border-box; overflow-y: auto; padding: 10px 12px;
           font-family: Arial, Helvetica, sans-serif; font-size: 12.5px; color: #1f2933; line-height: 1.45; }
  #panel h3 { margin: 0 0 2px; font-size: 17px; }
  #panel .mut { color: #52606d; }
  #panel .rol { background: #fdeee7; color: #9b3a12; border-radius: 3px; padding: 3px 6px; margin: 6px 0; }
  #panel .sec { font-weight: bold; margin: 10px 0 4px; }
  #panel table { width: 100%; border-collapse: collapse; }
  #panel td { padding: 2px 0; border-bottom: 1px solid #e4e7eb; }
  #panel td.n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  #panel .barra { display: inline-block; height: 7px; background: #2a78d6; border-radius: 2px; }
  #panel .top { display: flex; justify-content: space-between; align-items: center; color: #52606d; font-size: 11px; }
  #panel button { border: 1px solid #cfd6dd; background: #fff; border-radius: 3px; cursor: pointer; font-size: 11px; }
  #panel a { color: #2a78d6; cursor: pointer; text-decoration: underline; }
</style>
"""

PANEL_JS = """
<script>
var fijo = null;
var AYUDA = "<div class='top'><span>Información</span></div>" +
  "<p><b>Pasa el mouse</b> sobre una proteína (círculo) o una interacción (línea) para ver qué es.</p>" +
  "<p><b>Haz clic</b> para fijar la información aquí y leerla con calma. Clic en un espacio vacío para soltarla.</p>" +
  "<p><b>Busca</b> una proteína en la caja de arriba para ubicarla en el grafo. Al acercarte con la rueda del mouse " +
  "aparecen los nombres de todas las proteínas.</p>" +
  "<p class='mut'>El puntaje de cada interacción (0–1000) es la probabilidad, por mil, de que la asociación " +
  "funcional sea real según STRING.</p>";
function cabecera(f) {
  return "<div class='top'><span>" + (f ? "Fijado" : "Vista rápida · clic para fijar") + "</span>" +
         (f ? "<button onclick='soltar()'>✕ Cerrar</button>" : "") + "</div>";
}
function htmlNodo(id) {
  var n = INFO_N[id]; if (!n) return AYUDA;
  var h = "<h3>" + id + "</h3><div class='mut'>" + n.funcion + "</div><div class='rol'>" + n.rol + "</div>";
  h += "<div>" + n.grado + " interacciones · " + n.componente + "</div>";
  if (n.vecinas.length) {
    h += "<div class='sec'>Sus asociaciones más confiables</div><table>";
    n.vecinas.forEach(function (v) {
      h += "<tr><td><a onclick='ir(\\"" + v[0] + "\\")'>" + v[0] + "</a></td><td class='n'>" + v[1] +
           "</td><td class='n'>" + v[2] + "</td></tr>";
    });
    h += "</table>";
    if (n.total > n.vecinas.length) h += "<div class='mut'>… y " + (n.total - n.vecinas.length) + " más.</div>";
    h += "<div class='mut' style='margin-top:6px'>Puntaje y probabilidad de que la asociación sea real. " +
         "Clic en un nombre para ir a esa proteína, si está en el grafo.</div>";
  }
  return h;
}
function htmlArista(id) {
  var e = INFO_E[id]; if (!e) return AYUDA;
  var h = "<h3>" + e.u + " – " + e.v + "</h3>";
  h += "<div class='rol'>Asociación funcional · puntaje " + e.puntaje + " = " + e.prob + " de probabilidad de que sea real</div>";
  h += "<div class='mut'>Significa que las dos proteínas participan en un mismo proceso de la célula. " +
       "No necesariamente se tocan físicamente.</div>";
  h += "<div class='sec'>" + e.u + "</div><div class='mut'>" + e.fu + "</div>";
  h += "<div class='sec'>" + e.v + "</div><div class='mut'>" + e.fv + "</div>";
  if (e.evid.length) {
    h += "<div class='sec'>En qué evidencia se apoya</div><table>";
    e.evid.forEach(function (x) {
      h += "<tr><td><b>" + x[0] + "</b><br><span class='mut'>" + x[2] + "</span></td><td class='n'>" +
           "<span class='barra' style='width:" + Math.max(3, 60 * x[1]) + "px'></span> " + x[1].toFixed(2).replace(".", ",") + "</td></tr>";
    });
    h += "</table><div class='mut' style='margin-top:6px'>Cada tipo va de 0 a 1. STRING los combina en el puntaje final.</div>";
    if (e.solo_textos) h += "<div class='rol' style='margin-top:8px'>Esta asociación se apoya casi solo en artículos " +
      "científicos: las dos proteínas se estudian juntas (por ejemplo, porque ambas se relacionan con la resistencia), " +
      "pero STRING no tiene datos experimentales ni de bases de datos curadas que muestren que actúan juntas.</div>";
  } else if (!HAY_EVIDENCIA) {
    h += "<div class='mut' style='margin-top:8px'>El detalle por tipo de evidencia necesita el archivo detallado de STRING.</div>";
  }
  return h;
}
function mostrar(html, f) { document.getElementById("panel").innerHTML = cabecera(f) + html; }
function soltar() { fijo = null; network.unselectAll(); mostrar(AYUDA, false); }
function buscar(texto) {
  var q = (texto || "").trim().toLowerCase(), aviso = document.getElementById("aviso-busqueda");
  if (!q) { aviso.textContent = ""; return; }
  var id = Object.keys(network.body.nodes).find(function (n) { return n.toLowerCase() === q; });
  if (!id) {
    aviso.textContent = "«" + texto + "» no está en este grafo. Elígela en los controles o sube el nivel.";
    return;
  }
  aviso.textContent = "";
  network.selectNodes([id]);                       // resalta la proteína y todas sus interacciones
  network.focus(id, {scale: 1.4, animation: {duration: 600}});
  fijo = id; mostrar(htmlNodo(id), true);
}
function ir(id) {
  if (network.body.nodes[id]) { network.selectNodes([id]); network.focus(id, {scale: 1.4, animation: true}); }
  fijo = id; mostrar(htmlNodo(id), true);
}
mostrar(AYUDA, false);
network.on("hoverNode", function (p) { if (!fijo) mostrar(htmlNodo(p.node), false); });
network.on("hoverEdge", function (p) { if (!fijo) mostrar(htmlArista(p.edge), false); });
network.on("blurNode", function () { if (!fijo) mostrar(AYUDA, false); });
network.on("blurEdge", function () { if (!fijo) mostrar(AYUDA, false); });
var caja = document.getElementById("buscar");
caja.addEventListener("change", function () { buscar(caja.value); });
caja.addEventListener("keydown", function (e) { if (e.key === "Enter") buscar(caja.value); });
network.on("click", function (p) {
  if (p.nodes.length) { fijo = p.nodes[0]; mostrar(htmlNodo(p.nodes[0]), true); }
  else if (p.edges.length) { fijo = p.edges[0]; mostrar(htmlArista(p.edges[0]), true); }
  else { soltar(); }
});
</script>
"""


def datos_panel(nodos, aristas):
  """Información de cada proteína y cada interacción dibujada, para el panel (en JSON)."""
  desc = d.descripciones()
  evid = d.evidencias()
  comp_de = d.RED_ACTUAL.get("componente_de", {})
  comps = d.RED_ACTUAL.get("lista_componentes", [])
  info_n, info_e = {}, {}
  for u in nodos:
    if u not in a.grafo:
      continue
    i = comp_de.get(u, 0)
    tam = len(comps[i]) if comps else 0
    vecinas = sorted(a.grafo[u], key=lambda v: -a.peso[(u, v)])
    info_n[u] = {
      "funcion": funcion_corta(desc.get(u, ""), 160), "rol": d.rol_de(u), "grado": len(a.grafo[u]),
      "componente": (f"componente principal ({miles(tam)} proteínas)" if i == 0
                     else f"componente pequeña de {tam} proteínas"),
      "vecinas": [[v, a.peso[(u, v)], coma(a.peso[(u, v)] / 10, 1) + " %"] for v in vecinas[:10]],
      "total": len(vecinas),
    }
  for u, v in aristas:
    p = a.peso[(u, v)]
    ev = d.evidencia(u, v) or ()
    info_e[f"{u}|{v}"] = {
      "u": u, "v": v, "puntaje": p, "prob": coma(p / 10, 1) + " %",
      "fu": funcion_corta(desc.get(u, ""), 160), "fv": funcion_corta(desc.get(v, ""), 160),
      "evid": [[nombre, x / 1000, explica] for x, (_, nombre, explica) in zip(ev, t.CANALES) if x > 0],
      # Artículos >= 0,5 y ningún otro tipo de evidencia >= 0,15
      "solo_textos": bool(ev) and dict(zip([c for c, _, _ in t.CANALES], ev)).get("textmining", 0) >= 500
                     and all(x < 150 for x, (c, _, _) in zip(ev, t.CANALES) if c != "textmining"),
    }
  for e in info_e.values():
    e["evid"].sort(key=lambda x: -x[1])
  texto = ("<script>var INFO_N = " + json.dumps(info_n, ensure_ascii=False) + ";\n"
           "var INFO_E = " + json.dumps(info_e, ensure_ascii=False) + ";\n"
           "var HAY_EVIDENCIA = " + ("true" if evid else "false") + ";</script>")
  return texto.replace("</", "<\\/").replace("<\\/script>", "</script>")


def dibujar(nodos, aristas, colores, etiquetas, tamanos=None, estilos=None, alto=620, panel=True):
  """nodos: proteínas · aristas: pares (u, v) · colores/tamanos: por proteína ·
  etiquetas: proteínas que muestran su nombre · estilos: por arista {color, width, dashes}."""
  tamanos = tamanos or {}
  estilos = estilos or {}
  net = Network(height=f"{alto}px", width="100%", bgcolor="#ffffff", cdn_resources="in_line")
  for u in nodos:
    destacada = u in etiquetas
    net.add_node(u, label=u, title=None if panel and u in a.grafo else texto_nodo(u), color=colores.get(u, GRIS),
                 size=tamanos.get(u, 16 if destacada else 6),
                 font={"face": "Arial", "size": 20 if destacada else 8,
                       "color": "#1f2933" if destacada else "#52606d"})
  for u, v in aristas:
    e = estilos.get((u, v)) or estilos.get((v, u)) or {}
    base = e.get("color", "#c3cad3")
    net.add_edge(u, v, id=f"{u}|{v}", title=None if panel else texto_arista(u, v),
                 color={"color": base, "hover": RESALTE, "highlight": RESALTE},
                 width=e.get("width", 1), dashes=e.get("dashes", False))
  net.set_options("""
  { "physics": {"solver": "forceAtlas2Based", "stabilization": {"iterations": 300}},
    "nodes": {"scaling": {"label": {"drawThreshold": 7}}},
    "edges": {"smooth": false, "hoverWidth": 2.5, "selectionWidth": 2.5},
    "interaction": {"hover": true, "hoverConnectedEdges": true, "selectConnectedEdges": true,
                    "tooltipDelay": 80} }
  """)
  pagina = net.generate_html()
  if panel:
    pagina = pagina.replace("</head>", PANEL_CSS + "</head>", 1)
    pagina = pagina.replace('<div id="mynetwork" class="card-body"></div>',
                            '<div id="mynetwork" class="card-body"></div>'
                            f'<div id="lado" style="height:{alto}px">'
                            '<div id="buscador"><input id="buscar" list="lista-nodos" autocomplete="off" '
                            'placeholder="Buscar proteína en el grafo (ej. katG)">'
                            '<datalist id="lista-nodos">'
                            + "".join(f'<option value="{u}">' for u in sorted(nodos) if u in a.grafo) +
                            '</datalist><div class="aviso" id="aviso-busqueda"></div></div>'
                            '<div id="panel"></div></div>', 1)
    pagina = pagina.replace("</body>", datos_panel(list(nodos), aristas) + PANEL_JS + "</body>", 1)
  pagina = pagina.replace("</body>", """
<script>
function centrar() { if (typeof network !== "undefined") { network.redraw(); network.fit(); } }
function congelar() { if (typeof network !== "undefined") { network.setOptions({ physics: false }); centrar(); } }
if (typeof network !== "undefined") { network.once("stabilizationIterationsDone", congelar); }
setTimeout(congelar, 3000);
window.addEventListener("resize", centrar);
</script>
</body>""")
  if hasattr(st, "iframe"):
    st.iframe(pagina, height=alto + 20)
  else:
    components.html(pagina, height=alto + 20)


def funcion_corta(texto, largo=80):
  """Primera parte legible de la descripción de STRING (sin longitudes ni datos de secuencia)."""
  texto = re.sub(r"^.*?len: \d+ aa\.\s*", "", texto)      # quita "Rv1808, (MTV049.30), len: 409 aa."
  texto = re.split(r";|\s\(", texto)[0].strip()
  return texto if len(texto) <= largo else texto[:largo - 3] + "…"
