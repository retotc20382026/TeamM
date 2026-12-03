//responsable Marco
const MODULOS = {
  m1: "Tráfico y búsqueda",
  m2: "Ruteo de emergencias",
  m3: "Infraestructura y evacuación",
  m4: "Logística operativa",
};

const ETIQUETAS = {
  flujo_maximo: "Flujo máximo",
  orden_topologico: "Orden topológico",
  caminos_aumentantes: "Caminos aumentantes",
  primer_indice: "Primer índice",
  peso_usado: "Peso usado",
  valor_maximo: "Valor máximo",
  cuellos_de_botella: "Cuellos de botella",
  costo: "Costo",
  costo_total: "Costo total",
};

function formato(n) {
  return n.toLocaleString("es-MX", { maximumFractionDigits: 2 });
}

function marcasExtremos(ids) {
  if (!ids.length) return [];
  return [
    { id: ids[0], texto: "A", lleno: true },
    { id: ids[ids.length - 1], texto: "B", lleno: false },
  ];
}

function mapaRuta(d, p) {
  if (!d.ruta.length) {
    const marcas = [];
    if (p.get("origen")) marcas.push({ id: p.get("origen"), texto: "A", lleno: true });
    if (p.get("destino")) marcas.push({ id: p.get("destino"), texto: "B", lleno: false });
    return { marcas, leyenda: "Sin ruta entre esos nodos" };
  }
  return {
    rutas: [{ ids: d.ruta }],
    marcas: marcasExtremos(d.ruta),
    leyenda: (d.ruta.length - 1) + " tramos · " + formato(d.costo / 1000) + " km",
  };
}

const OPERACIONES = [
  {
    id: "autocompletar", modulo: "m1", titulo: "Autocompletar calles",
    descripcion: "Trie: el tiempo depende de la longitud del prefijo, O(L), no del tamaño del catálogo.",
    ruta: "/api/m1/autocompletar", vivo: true,
    campos: [
      { name: "prefijo", label: "Prefijo", tipo: "text", valor: "Zarago", requerido: true },
      { name: "k", label: "Resultados", tipo: "number", valor: 5, min: 1, max: 10 },
    ],
  },
  {
    id: "patron", modulo: "m1", titulo: "Buscar patrón en el log de tráfico",
    descripcion: "KMP sobre el historial de semáforos (V, A, R, B), O(n + m).",
    ruta: "/api/m1/patron", auto: true,
    campos: [{ name: "patron", label: "Patrón", tipo: "text", valor: "RRVAR", requerido: true }],
  },
  {
    id: "dijkstra", modulo: "m2", titulo: "Ruta más corta (Dijkstra)",
    descripcion: "Min-heap, O((V + E) log V). Respeta las calles de un solo sentido.",
    ruta: "/api/m2/dijkstra", auto: true, clic: ["origen", "destino"],
    mapa: (d, p) => mapaRuta(d, p),
    campos: [
      { name: "origen", label: "Nodo origen", tipo: "number", valor: 1, min: 1, requerido: true },
      { name: "destino", label: "Nodo destino", tipo: "number", valor: 900, min: 1, requerido: true },
    ],
  },
  {
    id: "dag", modulo: "m2", titulo: "Ruteo en DAG",
    descripcion: "Orden topológico y relajación de aristas, O(V + E). En modo crítico el destino es opcional.",
    ruta: "/api/m2/dag", auto: true, clic: ["origen", "destino"],
    mapa: (d, p) => mapaRuta(d, p),
    campos: [
      { name: "origen", label: "Nodo origen", tipo: "number", valor: 1, min: 1, requerido: true },
      { name: "modo", label: "Modo", tipo: "select", valor: "critico", opciones: [["min", "Mínimo"], ["critico", "Camino crítico"]] },
      { name: "destino", label: "Nodo destino (opcional)", tipo: "number", valor: "", min: 1 },
    ],
  },
  {
    id: "mst", modulo: "m3", titulo: "Fibra óptica (Kruskal)",
    descripcion: "Árbol de mínima extensión con Union-Find, O(E log E).",
    ruta: "/api/m3/mst", auto: true, campos: [],
    mapa: (d) => ({
      aristas: d.aristas.map((a) => [a.origen, a.destino]),
      leyenda: d.aristas.length + " tramos · " + formato(d.costo_total / 1000) + " km de fibra" + (d.conexo ? "" : " (no conexo)"),
    }),
  },
  {
    id: "flujo", modulo: "m3", titulo: "Evacuación (flujo máximo)",
    descripcion: "Edmonds-Karp, O(V E²). Marca los cuellos de botella del corte mínimo.",
    ruta: "/api/m3/flujo", auto: true, clic: ["fuente", "sumidero"],
    mapa: (d, p) => ({
      aristas: d.cuellos_de_botella.map((c) => [c.origen, c.destino]),
      marcas: [
        { id: p.get("fuente"), texto: "F", lleno: true },
        { id: p.get("sumidero"), texto: "S", lleno: false },
      ],
      leyenda: formato(d.flujo_maximo) + " autos/h · " + d.cuellos_de_botella.length + " cuellos de botella",
    }),
    campos: [
      { name: "fuente", label: "Nodo fuente", tipo: "number", valor: 1, min: 1, requerido: true },
      { name: "sumidero", label: "Nodo sumidero", tipo: "number", valor: 900, min: 1, requerido: true },
    ],
  },
  {
    id: "mochila", modulo: "m4", titulo: "Carga del camión (mochila 0/1)",
    descripcion: "Programación dinámica, O(N · W). Maximiza el valor sin exceder la capacidad.",
    ruta: "/api/m4/mochila", auto: true,
    barras: (d, p) => {
      const capacidad = Number(p.get("capacidad"));
      return [{ etiqueta: "Peso usado", valor: d.peso_usado, total: capacidad, texto: formato(d.peso_usado) + " de " + formato(capacidad) + " kg" }];
    },
    campos: [{ name: "capacidad", label: "Capacidad (kg)", tipo: "number", valor: 100, min: 0, requerido: true }],
  },
  {
    id: "tsp", modulo: "m4", titulo: "Ruta de recolección (agente viajero)",
    descripcion: "Ramificación y poda sobre la matriz de distancias. Muestra cuántas ramas se podaron.",
    ruta: "/api/m4/tsp", campos: [],
    mapa: (d) => {
      const ids = d.ruta.map((i) => mapa.tsp[i]);
      if (ids.some((id) => id === undefined)) return null;
      return {
        rutas: [{ ids }],
        marcas: ids.slice(0, -1).map((id, i) => ({ id, texto: String(i + 1), lleno: i === 0 })),
        leyenda: (ids.length - 1) + " paradas · " + formato(d.costo / 1000) + " km",
      };
    },
    barras: (d) => {
      const total = d.podadas + d.exploradas;
      const pct = total ? (100 * d.podadas) / total : 0;
      return [{ etiqueta: "Ramas podadas", valor: d.podadas, total, texto: formato(pct) + " % (" + formato(d.podadas) + " de " + formato(total) + ")" }];
    },
  },
];

const menu = document.getElementById("menu");
const estado = document.getElementById("estado");
const titulo = document.getElementById("titulo");
const descripcion = document.getElementById("descripcion");
const formulario = document.getElementById("formulario");
const resultado = document.getElementById("resultado");
const cuerpo = document.getElementById("cuerpo");
const pista = document.getElementById("mapa-pista");

const mapa = new Mapa({
  canvas: document.getElementById("mapa"),
  etiqueta: document.getElementById("mapa-etiqueta"),
  leyenda: document.getElementById("mapa-leyenda"),
});

let actual = null;
let modulosOk = {};
let controlador = null;
let mapaDisponible = true;
let turno = 0;

function el(tag, clase, texto) {
  const nodo = document.createElement(tag);
  if (clase) nodo.className = clase;
  if (texto !== undefined) nodo.textContent = texto;
  return nodo;
}

function nombreClave(k) {
  if (ETIQUETAS[k]) return ETIQUETAS[k];
  const t = k.replaceAll("_", " ");
  return t.charAt(0).toUpperCase() + t.slice(1);
}

function esEscalar(v) {
  return v === null || typeof v !== "object";
}

function texto(v) {
  if (v === null || v === undefined) return "—";
  if (typeof v === "boolean") return v ? "Sí" : "No";
  if (typeof v === "number") return formato(v);
  return String(v);
}

function dibujarMenu() {
  menu.replaceChildren();
  let grupo = null;
  for (const op of OPERACIONES) {
    if (op.modulo !== grupo) {
      grupo = op.modulo;
      menu.append(el("h3", "", MODULOS[grupo]));
    }
    const boton = el("button", actual && op.id === actual.id ? "activo" : "");
    boton.type = "button";
    boton.append(el("span", "", op.titulo));
    if (op.modulo in modulosOk) {
      boton.append(el("span", "punto " + (modulosOk[op.modulo] === "ok" ? "ok" : "mal")));
    }
    boton.addEventListener("click", () => seleccionar(op));
    menu.append(boton);
  }
}

function dibujarEstado() {
  estado.replaceChildren();
  for (const [clave, nombre] of Object.entries(MODULOS)) {
    const ok = modulosOk[clave] === "ok";
    const caja = el("span", "modulo");
    caja.append(el("span", "punto " + (clave in modulosOk ? (ok ? "ok" : "mal") : "")), document.createTextNode(clave.toUpperCase()));
    caja.title = nombre + ": " + (ok ? "datos cargados" : (modulosOk[clave] || "sin respuesta"));
    estado.append(caja);
  }
}

async function cargarEstado() {
  try {
    const r = await fetch("/api/health");
    const j = await r.json();
    modulosOk = j.modulos || {};
  } catch (e) {
    modulosOk = {};
  }
  dibujarEstado();
  dibujarMenu();
}

async function cargarMapa() {
  try {
    const r = await fetch("/api/mapa");
    const j = await r.json();
    if (!j.ok) throw new Error(j.error);
    mapa.cargar(j.resultado);
  } catch (e) {
    mapaDisponible = false;
    if (actual) actualizarDiseno(actual);
  }
}

function actualizarDiseno(op) {
  const conMapa = !!op.mapa && mapaDisponible;
  cuerpo.classList.toggle("sin-mapa", !conMapa);
  if (conMapa) mapa.redimensionar();
  pista.textContent = conMapa && op.clic ? "Clic en el mapa para elegir " + op.clic.join(" y ") : "";
}

function seleccionar(op) {
  actual = op;
  turno = 0;
  titulo.textContent = op.titulo;
  descripcion.textContent = op.descripcion;
  formulario.replaceChildren();
  mapa.capa(null);
  actualizarDiseno(op);

  for (const c of op.campos) {
    const etiqueta = el("label", "", c.label);
    let campo;
    if (c.tipo === "select") {
      campo = el("select");
      for (const [valor, nombre] of c.opciones) {
        const o = el("option", "", nombre);
        o.value = valor;
        campo.append(o);
      }
    } else {
      campo = el("input");
      campo.type = c.tipo;
      if (c.min !== undefined) campo.min = c.min;
      if (c.max !== undefined) campo.max = c.max;
    }
    campo.name = c.name;
    campo.value = c.valor;
    campo.required = !!c.requerido;
    etiqueta.append(campo);
    formulario.append(etiqueta);
  }

  const boton = el("button", "boton", "Ejecutar");
  boton.type = "submit";
  formulario.append(boton);
  dibujarMenu();

  if (op.vivo || op.auto) {
    ejecutar();
  } else {
    resultado.replaceChildren(el("p", "vacio", "Presione Ejecutar para ver el resultado."));
  }
}

function parametros() {
  const p = new URLSearchParams();
  for (const [k, v] of new FormData(formulario)) {
    if (String(v).trim() !== "") p.set(k, String(v).trim());
  }
  return p;
}

async function ejecutar() {
  const op = actual;
  if (!op) return;
  if (!formulario.checkValidity()) {
    if (!op.vivo) formulario.reportValidity();
    return;
  }
  if (controlador) controlador.abort();
  controlador = new AbortController();
  const boton = formulario.querySelector(".boton");
  boton.disabled = true;

  const params = parametros();
  const inicio = performance.now();
  try {
    const r = await fetch(op.ruta + "?" + params, { signal: controlador.signal });
    const j = await r.json();
    const total = performance.now() - inicio;
    if (j.ok) mostrar(op, j, total, params);
    else mostrarError(j.error || "Error " + r.status);
  } catch (e) {
    if (e.name !== "AbortError") mostrarError("No se pudo conectar con el servidor.");
  } finally {
    boton.disabled = false;
  }
}

function mostrarError(mensaje) {
  mapa.capa(null);
  resultado.replaceChildren(el("div", "aviso", mensaje));
}

function tarjeta(clave, valor) {
  const t = el("div", "tarjeta");
  t.append(el("small", "", nombreClave(clave)), el("strong", "", texto(valor)));
  return t;
}

function barra(b) {
  const caja = el("div", "barra");
  const cabeza = el("small");
  cabeza.append(el("span", "", b.etiqueta), el("b", "", b.texto));
  const fondo = el("div");
  const relleno = el("i");
  relleno.style.width = (b.total > 0 ? Math.min(100, (100 * b.valor) / b.total) : 0) + "%";
  fondo.append(relleno);
  caja.append(cabeza, fondo);
  return caja;
}

function chips(lista) {
  const caja = el("div", "chips");
  const limite = 40;
  for (const v of lista.slice(0, limite)) caja.append(el("span", "chip", texto(v)));
  if (lista.length > limite) caja.append(el("span", "chip mas", "+" + formato(lista.length - limite) + " más"));
  return caja;
}

function tabla(filas) {
  const limite = 15;
  const columnas = Object.keys(filas[0]);
  const t = el("table");
  const cabeza = el("tr");
  for (const c of columnas) cabeza.append(el("th", "", nombreClave(c)));
  t.append(cabeza);
  for (const fila of filas.slice(0, limite)) {
    const tr = el("tr");
    for (const c of columnas) tr.append(el("td", "", texto(fila[c])));
    t.append(tr);
  }
  const caja = el("div", "tabla");
  caja.append(t);
  if (filas.length > limite) caja.append(el("p", "vacio", "Mostrando " + limite + " de " + formato(filas.length) + " filas."));
  return caja;
}

function mostrar(op, json, totalMs, params) {
  const datos = json.resultado;
  const tiempos = el("div", "tiempos");
  tiempos.append(
    el("span", "etiqueta", "Algoritmo: " + formato(json.tiempo_ms) + " ms"),
    el("span", "etiqueta", "Respuesta total: " + formato(totalMs) + " ms"),
  );

  const tarjetas = el("div", "tarjetas");
  const bloques = [];
  for (const [k, v] of Object.entries(datos)) {
    if (esEscalar(v)) tarjetas.append(tarjeta(k, v));
    else if (Array.isArray(v) && v.length && v.every(esEscalar)) bloques.push([nombreClave(k) + " (" + formato(v.length) + ")", chips(v)]);
    else if (Array.isArray(v) && v.length) bloques.push([nombreClave(k) + " (" + formato(v.length) + ")", tabla(v)]);
    else if (Array.isArray(v)) tarjetas.append(tarjeta(k, "0 elementos"));
  }

  const salida = [tiempos];
  if (tarjetas.children.length) salida.push(tarjetas);
  if (op.barras) for (const b of op.barras(datos, params)) salida.push(barra(b));
  for (const [nombre, contenido] of bloques) {
    const b = el("div", "bloque");
    b.append(el("h4", "", nombre), contenido);
    salida.push(b);
  }

  let crudo = JSON.stringify(datos, null, 2);
  if (crudo.length > 30000) crudo = crudo.slice(0, 30000) + "\n... (recortado)";
  const detalle = el("details");
  detalle.append(el("summary", "", "Ver JSON completo"), el("pre", "", crudo));
  salida.push(detalle);

  resultado.replaceChildren(...salida);
  mapa.capa(op.mapa && mapaDisponible ? op.mapa(datos, params) : null);
}

mapa.alClic = (id) => {
  if (!actual || !actual.clic || !mapaDisponible) return;
  const campo = formulario.elements[actual.clic[turno % actual.clic.length]];
  turno++;
  if (!campo) return;
  campo.value = id;
  ejecutar();
};

formulario.addEventListener("submit", (e) => {
  e.preventDefault();
  ejecutar();
});

formulario.addEventListener("input", () => {
  if (actual && actual.vivo) ejecutar();
});

document.getElementById("zoom-mas").addEventListener("click", () => mapa.zoom(1.5));
document.getElementById("zoom-menos").addEventListener("click", () => mapa.zoom(1 / 1.5));
document.getElementById("zoom-ajustar").addEventListener("click", () => mapa.ajustar());

dibujarMenu();
dibujarEstado();
seleccionar(OPERACIONES[0]);
cargarEstado();
cargarMapa();