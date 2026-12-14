"use strict";

// Camada exploratória da rede de serras (ZPPB/LC 103/2020) e trampolins ecológicos além dos hiatos de 0 m.
(() => {
  const controle = el("ver-serras"), legenda = el("legenda-serras"), estado = el("estado-serras");
  if (!controle || !legenda || !estado) return;
  const padrao = estado.textContent;

  const estilos = {
    zppbio: { color: "#ae145b", fillColor: "#ae145b", weight: 2.2, dashArray: "8 4", fillOpacity: 0.12 },
    macico_serra: { color: "#14532d", fillColor: "#15803d", weight: 1.4, fillOpacity: 0.32 },
    trampolim: { color: "#0f766e", fillColor: "#14b8a6", weight: 1.4, fillOpacity: 0.52 },
    parque: { color: "#1d2b22", fillColor: "#2e6f40", weight: 2.5, fillOpacity: 0.72 },
    anel_500: { color: "#9c400d", weight: 2.2, fill: false },
    anel_3km: { color: "#47365d", weight: 2.0, dashArray: "7 5", fill: false },
    salto: { color: "#d97706", weight: 4.0, opacity: 0.95 },
    hiato_direto: { color: "#be123c", weight: 3.0, dashArray: "5 5", opacity: 0.9 },
    salto_mun: { color: "#0369a1", weight: 3.5, dashArray: "6 3", opacity: 0.9 }
  };

  let camada, carregando, subCamadas = [];

  const pane = mapa.createPane("serras");
  pane.style.zIndex = 447;

  function textoPopup(p) {
    if (p.classe === "cume") return `<strong>${esc(p.nome)}</strong><br><small>${esc(p.info || "")}</small>`;
    if (p.classe === "zppbio") return `<strong>${esc(p.nome)}</strong><br>Área aproximada: <strong>${Number(p.area_ha).toFixed(2).replace(".", ",")} ha</strong><br><small>LC 103/2020 / PDA 2019</small>`;
    if (p.classe === "trampolim") return `<strong>Trampolim ecológico · Rota ${esc(p.rota)}</strong><br>Fragmento: <strong>${Number(p.area_ha).toFixed(2).replace(".", ",")} ha</strong>${p.salto_m ? `<br>Salto de entrada: <strong>${Number(p.salto_m).toFixed(1).replace(".", ",")} m</strong>` : ""}`;
    if (p.classe === "macico_serra") return `<strong>Maciço ${esc(p.rota)}</strong><br>Floresta contínua: <strong>${Number(p.area_ha).toFixed(2).replace(".", ",")} ha</strong>${p.fonte ? `<br><small>Base: ${esc(p.fonte)}</small>` : ""}`;
    if (p.classe === "salto" || p.classe === "salto_mun" || p.classe === "hiato_direto") return `<strong>${esc(p.rotulo || "Salto entre fragmentos")}</strong>`;
    if (p.nome) return `<strong>${esc(p.nome)}</strong>`;
    return "";
  }

  function enquadrarFiltro(fn) {
    const alvos = subCamadas.filter(x => fn(x.props)).map(x => x.layer);
    if (!alvos.length && camada) return mapa.fitBounds(camada.getBounds(), { paddingTopLeft: [10, 71], paddingBottomRight: [10, 95], animate: false });
    const grp = L.featureGroup(alvos);
    mapa.fitBounds(grp.getBounds(), { paddingTopLeft: [16, 75], paddingBottomRight: [16, 95], maxZoom: 14, animate: false });
  }

  el("foco-serras-todos").onclick = () => {
    enquadrarFiltro(() => true);
    legenda.open = false;
  };
  el("foco-serras-saboo").onclick = () => {
    enquadrarFiltro(p => p.rota === "Saboó" || (p.rota || "").includes("Saboó") || p.id === "morro-do-saboo" || p.classe === "hiato_direto" || p.classe === "parque");
    legenda.open = false;
  };
  el("foco-serras-alto").onclick = () => {
    enquadrarFiltro(p => (p.rota || "").includes("Alto da Serra") || p.id === "alto-da-serra" || p.classe === "parque");
    legenda.open = false;
  };

  function atualizarUrl(ativo) {
    const url = new URL(location.href);
    if (ativo) url.searchParams.set("serras", "1");
    else url.searchParams.delete("serras");
    history.replaceState(null, "", url);
  }

  async function mudar() {
    if (!controle.checked) {
      camada?.remove();
      legenda.hidden = true;
      estado.textContent = padrao;
      atualizarUrl(false);
      return;
    }
    estado.textContent = "Carregando a rede de serras…";
    try {
      if (!camada) {
        carregando ??= fetch("dados/entorno/rede-serras.geojson?v=20261214.1").then(r => {
          if (!r.ok) throw Error(r.status);
          return r.json();
        }).then(d => {
          subCamadas = [];
          return L.geoJSON(d, {
            pane: "serras",
            smoothFactor: 0.3,
            style: f => estilos[f.properties.classe] || { color: "#333", weight: 1.5 },
            pointToLayer: (f, latlng) => L.circleMarker(latlng, {
              pane: "serras",
              radius: f.properties.id === "mata-da-camara" ? 7 : 6,
              color: "#fff",
              weight: 2,
              fillColor: f.properties.id === "mata-da-camara" ? "#1d2b22" : "#ae145b",
              fillOpacity: 0.95
            }),
            onEachFeature: (f, l) => {
              const p = f.properties || {};
              subCamadas.push({ props: p, layer: l });
              const pop = textoPopup(p);
              if (pop && !["anel_500", "anel_3km"].includes(p.classe)) {
                l.bindPopup(pop);
              }
              if (p.classe === "cume") {
                l.bindTooltip(p.nome, { direction: "top", offset: [0, -6] });
              }
            }
          });
        });
        camada = await carregando;
      }
      if (!controle.checked) return;
      camada.addTo(mapa);
      const foco = parametrosPortal.get("foco");
      if (foco === "saboo") el("foco-serras-saboo").click();
      else if (foco === "alto") el("foco-serras-alto").click();
      else enquadrarFiltro(() => true);
      legenda.hidden = false;
      el("dica-geo").textContent = "Rede de serras ZPPB e trampolins · Saboó (16,8 m), Alto da Serra (37,1 m), São João Novo (8,4 m)";
      estado.textContent = "Rede de serras ativa. Toque nas manchas ou saltos para medidas.";
      atualizarUrl(true);
    } catch (e) {
      carregando = null;
      if (!controle.checked) return;
      controle.checked = false;
      estado.textContent = "Rede de serras indisponível. Marque novamente para tentar.";
      console.error(e);
    }
  }

  controle.onchange = mudar;
  mapaPronto.then(() => {
    if (parametrosPortal.get("serras") === "1" && camadas.length) {
      controle.checked = true;
      mudar();
    }
  });
})();
