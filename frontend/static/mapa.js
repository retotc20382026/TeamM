class Mapa {
  constructor(elementos) {
    this.canvas = elementos.canvas;
    this.etiqueta = elementos.etiqueta;
    this.leyenda = elementos.leyenda;
    this.ctx = this.canvas.getContext("2d");
    this.pos = new Map();
    this.calles = [];
    this.tsp = [];
    this.capaActual = null;
    this.vista = { k: 1, x: 0, y: 0 };
    this.limites = null;
    this.ancho = 0;
    this.alto = 0;
    this.dpr = 1;
    this.listo = false;
    this.ajustado = false;
    this.kBase = 1;
    this.hover = null;
    this.alClic = null;
    this.pendiente = false;
    this.eventos();
    new ResizeObserver(() => this.redimensionar()).observe(this.canvas.parentElement);
  }

  cargar(datos) {
    let sumaLat = 0;
    let n = 0;
    for (const id in datos.nodos) {
      sumaLat += datos.nodos[id][0];
      n++;
    }
    const escala = Math.cos((sumaLat / Math.max(n, 1)) * Math.PI / 180);

    let minx = Infinity, miny = Infinity, maxx = -Infinity, maxy = -Infinity;
    this.pos = new Map();
    for (const id in datos.nodos) {
      const [lat, lon] = datos.nodos[id];
      const x = lon * escala;
      const y = -lat;
      this.pos.set(id, [x, y]);
      if (x < minx) minx = x;
      if (x > maxx) maxx = x;
      if (y < miny) miny = y;
      if (y > maxy) maxy = y;
    }
    this.limites = { minx, miny, ancho: Math.max(maxx - minx, 1e-9), alto: Math.max(maxy - miny, 1e-9) };
    this.calles = datos.calles.filter((c) => this.pos.has(c[0]) && this.pos.has(c[1]));
    this.tsp = datos.tsp || [];
    this.coordenadas = datos.nodos;
    this.listo = true;
    this.redimensionar();
  }

  capa(c) {
    this.capaActual = c;
    this.leyenda.textContent = c && c.leyenda ? c.leyenda : "";
    this.pedirDibujo();
  }

  redimensionar() {
    const caja = this.canvas.parentElement;
    const w = caja.clientWidth;
    const h = caja.clientHeight;
    if (!w || !h) return;
    this.dpr = window.devicePixelRatio || 1;
    this.ancho = w;
    this.alto = h;
    this.canvas.width = Math.round(w * this.dpr);
    this.canvas.height = Math.round(h * this.dpr);
    if (this.listo && !this.ajustado) this.ajustar();
    else this.pedirDibujo();
  }

  ajustar() {
    if (!this.listo || !this.ancho) return;
    const m = { izq: 28, der: 52, arr: 28, abajo: 48 };
    const l = this.limites;
    const libreX = this.ancho - m.izq - m.der;
    const libreY = this.alto - m.arr - m.abajo;
    const k = Math.min(libreX / l.ancho, libreY / l.alto);
    this.vista = {
      k,
      x: m.izq + (libreX - l.ancho * k) / 2 - l.minx * k,
      y: m.arr + (libreY - l.alto * k) / 2 - l.miny * k,
    };
    this.kBase = k;
    this.ajustado = true;
    this.pedirDibujo();
  }

  zoom(factor, cx, cy) {
    if (cx === undefined) {
      cx = this.ancho / 2;
      cy = this.alto / 2;
    }
    const v = this.vista;
    const nuevo = Math.min(Math.max(v.k * factor, this.kBase * 0.5), this.kBase * 300);
    const f = nuevo / v.k;
    v.x = cx - (cx - v.x) * f;
    v.y = cy - (cy - v.y) * f;
    v.k = nuevo;
    this.pedirDibujo();
  }

  pantalla(id) {
    const p = this.pos.get(id);
    if (!p) return null;
    return [p[0] * this.vista.k + this.vista.x, p[1] * this.vista.k + this.vista.y];
  }

  cercano(mx, my, radio) {
    let mejor = null;
    let mejorD = radio * radio;
    const { k, x, y } = this.vista;
    for (const [id, p] of this.pos) {
      const dx = p[0] * k + x - mx;
      const dy = p[1] * k + y - my;
      const d = dx * dx + dy * dy;
      if (d < mejorD) {
        mejorD = d;
        mejor = id;
      }
    }
    return mejor;
  }

  eventos() {
    const c = this.canvas;
    let arrastre = null;

    c.addEventListener("pointerdown", (e) => {
      arrastre = { x: e.offsetX, y: e.offsetY, vx: this.vista.x, vy: this.vista.y, movido: false };
      c.setPointerCapture(e.pointerId);
      c.classList.add("arrastrando");
    });

    c.addEventListener("pointermove", (e) => {
      if (arrastre) {
        const dx = e.offsetX - arrastre.x;
        const dy = e.offsetY - arrastre.y;
        if (Math.abs(dx) + Math.abs(dy) > 4) arrastre.movido = true;
        if (arrastre.movido) {
          this.vista.x = arrastre.vx + dx;
          this.vista.y = arrastre.vy + dy;
          this.pedirDibujo();
        }
        return;
      }
      const id = this.cercano(e.offsetX, e.offsetY, 12);
      if (id !== this.hover) {
        this.hover = id;
        this.etiqueta.textContent = id ? "Nodo " + id : "";
        this.pedirDibujo();
      }
    });

    c.addEventListener("pointerup", (e) => {
      c.classList.remove("arrastrando");
      if (arrastre && !arrastre.movido && this.alClic) {
        const id = this.cercano(e.offsetX, e.offsetY, 14);
        if (id) this.alClic(id);
      }
      arrastre = null;
    });

    c.addEventListener("pointerleave", () => {
      if (this.hover) {
        this.hover = null;
        this.etiqueta.textContent = "";
        this.pedirDibujo();
      }
    });

    c.addEventListener("wheel", (e) => {
      e.preventDefault();
      this.zoom(e.deltaY < 0 ? 1.2 : 1 / 1.2, e.offsetX, e.offsetY);
    }, { passive: false });
  }

  pedirDibujo() {
    if (this.pendiente) return;
    this.pendiente = true;
    requestAnimationFrame(() => {
      this.pendiente = false;
      this.dibujar();
    });
  }

  dibujar() {
    const c = this.ctx;
    if (!this.ancho) return;
    c.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    c.fillStyle = "#fafafa";
    c.fillRect(0, 0, this.ancho, this.alto);
    if (!this.listo) return;

    this.dibujarCalles();
    const capa = this.capaActual;
    if (capa) {
      if (capa.aristas) this.dibujarAristas(capa.aristas);
      if (capa.rutas) for (const r of capa.rutas) this.dibujarRuta(r);
      if (capa.marcas) for (const m of capa.marcas) this.dibujarMarca(m);
    }
    if (this.hover) this.dibujarHover();
  }

  fuera(p, q) {
    const w = this.ancho;
    const h = this.alto;
    return (p[0] < 0 && q[0] < 0) || (p[0] > w && q[0] > w) || (p[1] < 0 && q[1] < 0) || (p[1] > h && q[1] > h);
  }

  dibujarCalles() {
    const c = this.ctx;
    const flechas = [];
    c.strokeStyle = "#cdcdcd";
    c.lineWidth = 1;
    c.beginPath();
    for (const [a, b, unSentido] of this.calles) {
      const p = this.pantalla(a);
      const q = this.pantalla(b);
      if (this.fuera(p, q)) continue;
      c.moveTo(p[0], p[1]);
      c.lineTo(q[0], q[1]);
      if (unSentido && Math.hypot(q[0] - p[0], q[1] - p[1]) > 24) flechas.push([p, q]);
    }
    c.stroke();

    c.strokeStyle = "#8f8f8f";
    c.beginPath();
    for (const [p, q] of flechas) {
      const ang = Math.atan2(q[1] - p[1], q[0] - p[0]);
      const tx = (p[0] + q[0]) / 2 + 3 * Math.cos(ang);
      const ty = (p[1] + q[1]) / 2 + 3 * Math.sin(ang);
      c.moveTo(tx - 5 * Math.cos(ang - 0.5), ty - 5 * Math.sin(ang - 0.5));
      c.lineTo(tx, ty);
      c.lineTo(tx - 5 * Math.cos(ang + 0.5), ty - 5 * Math.sin(ang + 0.5));
    }
    c.stroke();
  }

  trazar(puntos, cerrada) {
    const c = this.ctx;
    c.beginPath();
    puntos.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
    if (cerrada) c.closePath();
  }

  dibujarAristas(aristas) {
    const c = this.ctx;
    c.lineCap = "butt";
    for (const [color, ancho] of [["#ffffff", 6], ["#161616", 3]]) {
      c.strokeStyle = color;
      c.lineWidth = ancho;
      c.beginPath();
      for (const [a, b] of aristas) {
        const p = this.pantalla(a);
        const q = this.pantalla(b);
        if (!p || !q || this.fuera(p, q)) continue;
        c.moveTo(p[0], p[1]);
        c.lineTo(q[0], q[1]);
      }
      c.stroke();
    }
  }

  dibujarRuta(ruta) {
    const c = this.ctx;
    const puntos = ruta.ids.map((id) => this.pantalla(id)).filter(Boolean);
    if (puntos.length < 2) return;
    c.lineJoin = "round";
    c.lineCap = "round";
    c.strokeStyle = "#ffffff";
    c.lineWidth = 7;
    this.trazar(puntos, ruta.cerrada);
    c.stroke();
    c.strokeStyle = "#161616";
    c.lineWidth = 3.5;
    this.trazar(puntos, ruta.cerrada);
    c.stroke();
    c.lineCap = "butt";
  }

  dibujarMarca(marca) {
    const c = this.ctx;
    const p = this.pantalla(marca.id);
    if (!p) return;
    const lado = 20;
    c.fillStyle = marca.lleno ? "#161616" : "#ffffff";
    c.strokeStyle = "#161616";
    c.lineWidth = 2;
    c.fillRect(p[0] - lado / 2, p[1] - lado / 2, lado, lado);
    c.strokeRect(p[0] - lado / 2, p[1] - lado / 2, lado, lado);
    c.fillStyle = marca.lleno ? "#ffffff" : "#161616";
    c.font = "bold 11px system-ui, sans-serif";
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillText(marca.texto, p[0], p[1] + 0.5);
  }

  dibujarHover() {
    const c = this.ctx;
    const p = this.pantalla(this.hover);
    if (!p) return;
    c.strokeStyle = "#161616";
    c.lineWidth = 1.5;
    c.strokeRect(p[0] - 5, p[1] - 5, 10, 10);
  }
}
