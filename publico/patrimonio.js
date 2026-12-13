"use strict";

// Complemento de leitura. Não adicionar estes pontos ao dossiê por imóvel.
function iniciarPatrimonio({controle, legenda, estado, baseSeVazia, local}) {
  const lista = el("patrimonio-opcoes").content.cloneNode(true);
  legenda.replaceChildren(lista);
  legenda.classList.add("patrimonio");
  const seletor = el("pat-local"), base = el("pat-base"), raio = el("pat-raio");
  seletor.value = local;
  el("nome-simulacao").textContent = "Pesquisa, patrimônio e mata";
  const nome = () => seletor.selectedOptions[0].text;
  const resumo = legenda.querySelector("summary");
  const grupo = L.layerGroup();
  const estilos = {
    parque: {color: "#254931", fillColor: "#d4e2ca", weight: 2, fillOpacity: .78},
    vegetacao: {color: "#92bb77", weight: 0, fillOpacity: .94},
    ligada: {color: "#006647", weight: 0, fillOpacity: .98},
    rios: {color: "#167ab4", weight: 1.2, fill: false},
    "500": {color: "#9c400d", weight: 2.4, fill: false},
    "3000": {color: "#47365d", weight: 2.4, dashArray: "7 5", fill: false},
    tres_maio: {color: "#352539", weight: 2, fill: false},
    mario_andrade: {color: "#7628a3", weight: 3, fill: false, className:"via-mario"},
    silveira_vieira: {color: "#95470b", weight: 3, dashArray:"6 4", fill: false, className:"via-silveira"},
    subzona_apta: {color: "#ae145b", weight: 2.5, dashArray:"12 4 3 4", fill:false},
    janela: {color: "#4c3293", weight: 2.5, dashArray: "4 4", fill: false}
  };
  let dados, tarefa, camadasGeo, pontos, conjunto = false, verVias = false;
  function preparar([info, geo]) {
    const layers = {};
    for (const f of geo.features) {
      const {classe, local, raio} = f.properties;
      const estilo = estilos[classe] || (classe.endsWith("_ligada") ? estilos.ligada : estilos.vegetacao);
      const chave = classe === "janela" ? local + raio : classe;
      layers[chave] = L.geoJSON(f, {style: estilo, interactive: false, pane: "matas", smoothFactor: .1});
    }
    const locais = {};
    for (const k of Array.from(seletor.options, o => o.value)) {
      const r = info.cnefe.linhas[k];
      const pos = [+r[4], +r[5]];
      if (!pos.every(Number.isFinite) || !info.locais[k]) throw Error("Rever pontos");
      locais[k] = pos;
      for (const d of ["100", "250", "500"]) {
        if (!layers[k+d] || !info.locais[k].janelas[d]) throw Error("Janela ausente");
      }
    }
    for (const k of ["500","3000","tres_maio","mario_andrade","silveira_vieira","subzona_apta","rios","parque","municipal","estadual","comum",
                     "municipal_ligada","estadual_ligada","comum_ligada"]) {
      if (!layers[k]) throw Error("Camada ausente");
    }
    camadasGeo = layers;
    pontos = locais;
    dados = info;
  }
  function mostrar() {
    const id = seletor.value, qual = base.value, d = raio.value;
    const local = dados.locais[id], janela = local.janelas[d], v = janela.vegetacao[qual];
    grupo.clearLayers();
    for (const k of [qual, qual+"_ligada", "parque", "rios", "500", "3000", id+d]) {
      grupo.addLayer(camadasGeo[k]);
    }
    const apta = id === "apta";
    el("apta-referencias").hidden = !apta;
    el("pat-limite-3km").hidden = verVias;
    el("pat-subzona").hidden = verVias;
    el("pat-fontes").hash = apta ? "apta-regional-de-sao-roque" : "patrimonio-e-mata";
    if (apta) {
      grupo.addLayer(camadasGeo.tres_maio);
      grupo.addLayer(camadasGeo.mario_andrade);
      grupo.addLayer(camadasGeo.silveira_vieira);
      if (!verVias) grupo.addLayer(camadasGeo.subzona_apta);
      const r = dados.confronto.apta.janelas[d];
      el("apta-teste").textContent = "No cruzamento das duas bases, houve ligação em " +
        r.com_area + " de " + dados.confronto.apta.alinhamentos + " desenhos. " +
        (r.trajeto_fixo_m2 === 0 ? "O caminho muda de posição. " : "") +
        "O mapa não mede a conservação da unidade.";
    }
    for (const k of [id, ...Object.keys(pontos).filter(k => k !== id)]) {
      if (verVias && k !== "apta") continue;
      const marco = L.circleMarker(pontos[k], {pane:"matas", interactive:false, radius:6,
        weight:2, color:"#fff", fillColor:"#9b0041", fillOpacity:1});
      grupo.addLayer(marco);
      if (conjunto || verVias) marco.bindTooltip(k === "apta" ? "APTA" : k === "brasital" ? "Brasital" : "Sítio Santo Antônio",
        {permanent:true, direction:k === "brasital" ? "bottom" : "top", offset:[0,k === "brasital" ? 4 : -4]});
    }
    if (verVias) {
      grupo.removeLayer(camadasGeo["3000"]);
      grupo.addLayer(L.tooltip({permanent:true, direction:"bottom", offset:[0,10]})
        .setLatLng(pontoParque).setContent("Mata da Câmara"));
    }
    const ha = v => v.toFixed(2).replace(".", ",");
    resumo.textContent = (verVias ? "Vias · " : "") + nome() + " · " + d + " m · " + base.selectedOptions[0].text + " · legenda";
    el("pat-conta").textContent = "Vegetação na janela de " + d + " m, " + ha(v.total_ha) +
      " ha. O desenho liga " + ha(v.ligada_ha) + " ha ao parque. A drenagem soma " +
      janela.drenagem_m.toLocaleString("pt-BR") + " m na janela inteira.";
    el("dica-geo").textContent = ha(v.ligada_ha) + " ha ligados · teste cartográfico";
    el("pat-distancia").textContent = "Endereço do IBGE a cerca de " +
      local.distancia_divisa_m.toLocaleString("pt-BR") + " m da divisa do parque.";
  }
  function ajustar(geral) {
    verVias = false;
    conjunto = geral;
    mostrar();
    mapa.fitBounds(camadasGeo[geral ? "3000" : seletor.value + raio.value].getBounds(),
      {paddingTopLeft: [18,110], paddingBottomRight: [18,95], animate:false});
    legenda.open = false;
  }
  function selecionar() {
    const url = new URL(location.href);
    url.searchParams.set("patrimonio", seletor.value);
    history.replaceState(null, "", url);
    const volta = el("voltar-estudo");
    if (volta && ["#patrimonio-e-mata","#apta-regional-de-sao-roque"].includes(volta.hash)) {
      volta.hash = seletor.value === "apta" ? "apta-regional-de-sao-roque" : "patrimonio-e-mata";
    }
    ajustar(false);
  }
  seletor.onchange = raio.onchange = selecionar;
  base.onchange = () => { mostrar(); legenda.open = false; };
  el("apta-vias").onclick = () => {
    verVias = true;
    conjunto = false;
    mostrar();
    const limites = L.latLngBounds(camadasGeo.apta500.getBounds()).extend(camadasGeo.parque.getBounds());
    mapa.fitBounds(limites, {paddingTopLeft:[15,105], paddingBottomRight:[15,90], animate:false});
    legenda.open = false;
  };
  el("pat-geral").onclick = () => ajustar(true);
  el("pat-zoom").onclick = () => ajustar(false);
  async function mudar() {
    if (!controle.checked) {
      grupo.remove();
      legenda.hidden = true;
      baseSeVazia();
      sinalizarParque();
      estado.textContent = "Marque para comparar o patrimônio e as matas.";
      return;
    }
    try {
      estado.textContent = "Carregando as cartas de vegetação…";
      tarefa ??= Promise.all(["json","geojson"].map(async ext => {
        const res = await fetch("dados/entorno/patrimonio." + ext + "?v=20261213.7");
        if (!res.ok) throw Error(res.status);
        return res.json();
      })).then(preparar);
      await tarefa;
      if (!controle.checked) return;
      grupo.addTo(mapa);
      legenda.hidden = false;
      sinalizarParque();
      ajustar(false);
      estado.textContent = "Use a legenda para trocar a base, o local ou a distância.";
    } catch {
      tarefa = null;
      grupo.remove();
      legenda.hidden = true;
      controle.checked = false;
      baseSeVazia();
      estado.textContent = "Não foi possível abrir os mapas do patrimônio. Marque para tentar novamente.";
      el("dica-geo").textContent = "Falha no mapa de patrimônio. Tente de novo em Camadas.";
    }
  }
  controle.onchange = mudar;
  mapaPronto.then(() => { controle.checked = true; mudar(); });
}
