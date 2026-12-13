"use strict";

// O recorte de pesquisa é opcional e nunca entra no dossiê por ponto.
(() => {
  const controle = el("ver-matas"), legenda = el("legenda-matas"), estado = el("estado-matas");
  const padrao = estado.textContent;
  const estilos = {
    parque: { color: "#254931", fillColor: "#d4e2ca", weight: 2.4, fillOpacity: .75 },
    interior: { color: "#6eb39b", weight: 0, fillOpacity: .83 },
    ligada: { color: "#006647", weight: .7, fillOpacity: .92 },
    outra: { color: "#476c34", fillColor: "#a0c88a", weight: .7, fillOpacity: .92 },
    subzona: { color: "#ae145b", weight: 3, dashArray: "12 4 2 4", fill: false },
    drenagem: { color: "#167ab4", weight: 1.4, fill: false },
    "500": { color: "#9c400d", weight: 2.6, fill: false },
    "1000": { color: "#47365d", weight: 2.5, dashArray: "7 5", fill: false }
  };
  let camada, carregando, janela;
  function enquadrar(trecho) {
    const destino = trecho ? janela : camada.getBounds();
    mapa.fitBounds(destino, {paddingTopLeft: [10, 71], paddingBottomRight: [10, 102], animate: false});
    legenda.querySelector("summary").textContent = trecho
      ? "Noroeste · simulação e legenda" : "Simulação de 500 m a 1 km · legenda";
    legenda.open = false;
  }
  function mudarFoco(trecho) {
    enquadrar(trecho);
    legenda.querySelector("summary").focus({preventScroll:true});
  }
  el("foco-subzona").onclick = () => mudarFoco(true);
  el("foco-matas").onclick = () => mudarFoco(false);
  const pane = mapa.createPane("matas");
  pane.style.zIndex = 445;
  pane.style.pointerEvents = "none";
  function baseSeVazia() {
    if (camadas.some(c => c.visivel)) return;
    const inicial = porId("pda-hidrografia");
    if (!inicial) return;
    inicial.visivel = true;
    atualizarCamada(inicial);
    renderLista();
    focarEntorno();
  }
  async function mudar() {
    if (!controle.checked) {
      camada?.remove();
      legenda.hidden = true;
      baseSeVazia();
      sinalizarParque();
      estado.textContent = padrao;
      return;
    }
    estado.textContent = "Carregando a simulação…";
    try {
      if (!camada) {
        carregando ??= fetch("dados/entorno/triagem.geojson?v=20261213.1").then(r => {
          if (!r.ok) throw Error(r.status);
          return r.json();
        }).then(d => {
          const classes = new Set(d.features.map(f => f.properties.classe));
          if (Object.keys(estilos).some(k => !classes.has(k))) throw Error("Dados incompletos");
          const [o, s, l, n] = d.features.find(f => f.properties.classe === "subzona").properties.janela_exterior;
          if (![o,s,l,n].every(Number.isFinite) || o >= l || s >= n) throw Error("Janela inválida");
          janela = L.latLngBounds([s,o],[n,l]);
          return L.geoJSON(d, {
            pane: "matas", interactive: false, smoothFactor: 0.2,
            style: f => estilos[f.properties.classe]
          });
        });
        camada = await carregando;
      }
      if (!controle.checked) return;
      camada.addTo(mapa);
      enquadrar(parametrosPortal.get("foco") === "noroeste");
      legenda.hidden = false;
      if (!camadas.some(c => c.visivel)) el("dica-geo").textContent = "Mata da Câmara · Inventário SP e PDA · sem efeito legal";
      sinalizarParque();
      estado.textContent = "Simulação ativa sobre as cartas. Desmarque para ocultar.";
    } catch {
      carregando = null;
      if (!controle.checked) return;
      controle.checked = false;
      baseSeVazia();
      estado.textContent = "Simulação indisponível. Marque de novo para tentar carregar.";
      el("dica-geo").textContent = "Falha na simulação. Tente de novo em Camadas.";
    }
  }
  controle.onchange = mudar;
  mapaPronto.then(() => {
    if (parametrosPortal.get("matas") === "1" && camadas.length) {
      controle.checked = true;
      mudar();
    }
  });
})();
