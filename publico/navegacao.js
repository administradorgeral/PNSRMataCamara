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
    if (!achado && (parametrosPortal.get("camada")?.startsWith("pda-") || parametrosPortal.get("matas") === "1") && id === "zona-de-amortecimento-e-revisao-rejeitada") {
      volta.href += parametrosPortal.get("matas") === "1" ? "#matas-alem-dos-500-metros" : "#mapas-ambientais-de-sao-roque";
    }
    volta.textContent = "← Estudo";
    volta.setAttribute("aria-label", "Voltar ao estudo · " + estudos[id].titulo);
  }
});
