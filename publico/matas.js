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
  const ampliada = parametrosPortal.get("alcance") === "1500";
  const arquivo = ampliada ? "alcance" : "triagem";
  const verFaces = el("ver-faces");
  const trechoFaces = el("trecho-faces");
  let faces, realce;
  function limparTrecho() {
    if (realce) camada.removeLayer(realce);
    realce = null;
    trechoFaces.value = "";
    el("texto-faces").textContent = "";
  }
  function prepararTrechos() {
    const focos = faces.feature.properties.focos;
    for (const [i, foco] of focos.entries()) {
      trechoFaces.add(new Option(foco.nome, String(i)));
    }
    trechoFaces.disabled = false;
    trechoFaces.onchange = () => {
      const foco = focos[trechoFaces.value];
      limparTrecho();
      if (!foco) return enquadrar(false);
      trechoFaces.value = String(focos.indexOf(foco));
      if (!verFaces.checked) {
        verFaces.checked = true;
        verFaces.onchange();
      }
      realce = L.geoJSON(foco.geometry, {pane: "matas", interactive: false,
        style: {color: "#ffef43", weight: 5, opacity: 1, fill: false}});
      camada.addLayer(realce);
      mapa.fitBounds(realce.getBounds(), {maxZoom: 17, padding: [46, 105], animate: false});
      el("texto-faces").textContent = foco.ha.toFixed(2).replace(".", ",") +
        " ha de mata a até 25 m dessas faces. " + (focos.indexOf(foco) < 2
          ? "Salvetti e Engenho alcançam juntos 2,41 ha, dos quais 1,68 ha perto de ambos."
          : "Outros logradouros podem alcançar a mesma área.");
      legenda.querySelector("summary").textContent = "Em amarelo · " + foco.nome;
      legenda.open = false;
      legenda.querySelector("summary").focus({preventScroll: true});
    };
  }
  if (ampliada) {
    estilos.faces = {color: "#352539", weight: 1.2, opacity: .8, fill: false};
    verFaces.checked = parametrosPortal.get("vias") === "1";
    verFaces.onchange = () => {
      if (!camada || !faces) return;
      if (verFaces.checked) camada.addLayer(faces);
      else {
        camada.removeLayer(faces);
        if (realce) enquadrar(false);
      }
      const url = new URL(location.href);
      if (verFaces.checked) url.searchParams.set("vias", "1");
      else url.searchParams.delete("vias");
      history.replaceState(null, "", url);
    };
    el("opcao-faces").hidden = false;
    estilos.base = estilos.interior;
    estilos.referencia = {color: "#db9227", weight: 0, fillOpacity: .94};
    estilos.comum = {...estilos.ligada, fillOpacity: 1};
    estilos["1500"] = estilos["1000"];
    for (const k of ["interior", "outra", "ligada", "1000"]) delete estilos[k];
    legenda.classList.add("ampliada");
    el("distancia-matas").textContent = "1,5 km";
    el("ligacao-matas").textContent = "Caminho comum nos 33 alinhamentos";
    el("restante-matas").textContent = "Restante da mata ligada no desenho original";
    el("estudo-matas").hash = verFaces.checked ? "vias-turismo-e-protecao-da-paisagem" : "ate-onde-a-mata-continua";
    const troca = el("trocar-matas");
    troca.href = "?matas=1&estudo=zona-de-amortecimento-e-revisao-rejeitada";
    troca.textContent = "Ver todas as matas até 1 km →";
  }
  let camada, carregando, janela;
  function enquadrar(trecho) {
    limparTrecho();
    const destino = trecho ? janela : camada.getBounds();
    mapa.fitBounds(destino, {paddingTopLeft: [10, 71], paddingBottomRight: [10, 102], animate: false});
    legenda.querySelector("summary").textContent = trecho
      ? "Noroeste · simulação e legenda" : ampliada ? "Ligações até 1,5 km · legenda" : "Simulação de 500 m a 1 km · legenda";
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
        carregando ??= fetch("dados/entorno/" + arquivo + ".geojson?v=20261213.4").then(r => {
          if (!r.ok) throw Error(r.status);
          return r.json();
        }).then(d => {
          const classes = new Set(d.features.map(f => f.properties.classe));
          if (Object.keys(estilos).some(k => !classes.has(k))) throw Error("Dados incompletos");
          const [o, s, l, n] = d.features.find(f => f.properties.classe === "subzona").properties.janela_exterior;
          if (![o,s,l,n].every(Number.isFinite) || o >= l || s >= n) throw Error("Janela inválida");
          janela = L.latLngBounds([s,o],[n,l]);
          const simulacao = L.geoJSON(d, {
            onEachFeature: (f, l) => { if (f.properties.classe === "faces") faces = l; },
            pane: "matas", interactive: false, smoothFactor: 0.2,
            style: f => estilos[f.properties.classe]
          });
          if (faces && !verFaces.checked) simulacao.removeLayer(faces);
          return simulacao;
        });
        camada = await carregando;
        if (faces && !trechoFaces.options[1]) prepararTrechos();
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
  const local = parametrosPortal.get("patrimonio");
  if (parametrosPortal.get("matas") === "1" && ["brasital","sitio","apta"].includes(local)) {
    iniciarPatrimonio({controle, legenda, estado, baseSeVazia, local});
    return;
  }
  controle.onchange = mudar;
  mapaPronto.then(() => {
    if (parametrosPortal.get("matas") === "1" && camadas.length) {
      controle.checked = true;
      mudar();
    }
  });
})();
