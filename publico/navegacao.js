"use strict";

// O mapa e o leitor continuam utilizáveis se o índice editorial estiver indisponível.
const parametrosPortal = new URLSearchParams(location.search);
const indiceEstudos = fetch(new URL("dados/estudos.json", document.currentScript.src))
  .then(res => res.ok ? res.json() : {}).catch(() => ({}));

function urlEstudo(id, prefixo = "") {
  return prefixo + "estudos/" + encodeURIComponent(id.split("/").pop()) + ".html";
}

indiceEstudos.then(estudos => {
  const id = parametrosPortal.get("estudo");
  const volta = document.getElementById("voltar-estudo");
  if (volta && Object.hasOwn(estudos, id)) {
    const achado = parametrosPortal.get("achado");
    volta.href = urlEstudo(id, volta.dataset.prefixo || "") + (/^[1-9]\d*$/.test(achado) ? "#achado-" + achado : "");
    if (!achado && ["apa-itupararanga", "anexo-3-3-5-1planialtimetrico-e-rede-de-drenagem"].includes(parametrosPortal.get("camada")) && id === "zona-de-amortecimento-e-revisao-rejeitada") {
      volta.href += "#agua-e-clima";
    }
    else if (!achado && parametrosPortal.get("serras") === "1" && id === "zona-de-amortecimento-e-revisao-rejeitada") {
      volta.href += "#morro-do-saboo";
    }
    else if (!achado && (parametrosPortal.get("camada")?.startsWith("pda-") || parametrosPortal.get("matas") === "1") && id === "zona-de-amortecimento-e-revisao-rejeitada") {
      if (parametrosPortal.get("matas") !== "1") volta.href += "#mapas-ambientais-de-sao-roque";
      else if (parametrosPortal.get("patrimonio") === "apta") volta.href += "#apta-regional-de-sao-roque";
      else if (["brasital","sitio"].includes(parametrosPortal.get("patrimonio"))) volta.href += "#patrimonio-e-mata";
      else if (parametrosPortal.get("alcance") === "1500") volta.href += parametrosPortal.get("vias") === "1"
        ? "#vias-turismo-e-protecao-da-paisagem" : "#ate-onde-a-mata-continua";
      else volta.href += parametrosPortal.get("foco") === "noroeste"
        ? "#o-que-fica-de-fora-a-noroeste" : "#matas-alem-dos-500-metros";
    }
    volta.textContent = "← Estudo";
    volta.setAttribute("aria-label", "Voltar ao estudo · " + estudos[id].titulo);
  }
});
