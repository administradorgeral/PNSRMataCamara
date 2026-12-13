"use strict";

// A grade de vistoria só altera a ilustração. Não entra na consulta por imóvel.
(() => {
  const figura = document.getElementById("comparador-no");
  const pegar = seletor => figura.querySelector(seletor);
  const botoes = [...figura.querySelectorAll("button[data-trecho]")];
  const mapa = pegar(".no-mapa");
  const quadro = pegar("#no-cobertura"), cena = pegar("#no-cena");
  const frases = {
    pixels: "O contorno branco marca sete pixels de 20 m classificados como sem vegetação pelo Sentinel em novembro. A imagem de julho permite comparar a mesma posição.",
    todos: "Cada quadrado mede 200 m de lado. O norte fica para cima.",
    A: "A · Teste além de 500 m. Confira a passagem estreita e a drenagem.",
    B: "B · Teste além de 500 m. Compare os dois desenhos e verifique por onde a mata segue.",
    C: "C · Dentro dos 500 m. Confira se há outra passagem indicada pelo mapa municipal.",
    D: "D · Dentro dos 500 m. Observe a continuidade nas margens e as possíveis barreiras.",
    E: "E · Na borda do parque. O teste considera somente a porção externa ao parque."
  };
  function exibir(imagem, ativa) {
    imagem.setAttribute("display", ativa ? "inline" : "none");
  }
  function escolher(botao) {
    const trecho = botao.dataset.trecho;
    exibir(pegar("#no-pixels"), trecho === "pixels");
    if (trecho === "pixels") {
      cena.value = "sentinel";
      quadro.value = "";
    }
    desenhar();
    mapa.setAttribute("viewBox", botao.dataset.vista);
    mapa.classList.toggle("no-detalhe", trecho !== "todos");
    botoes.forEach(b => b.setAttribute("aria-pressed", String(b === botao)));
    for (const g of figura.querySelectorAll("[data-quadrado]")) {
      exibir(g, trecho === "todos" || g.dataset.quadrado === trecho);
    }
    pegar("#no-situacao").textContent = frases[trecho];
    pegar("#no-titulo").textContent = frases[trecho];
  }
  function desenhar() {
    const teste = quadro.value === "recuo";
    exibir(pegar("#no-cbers"), cena.value === "cbers");
    exibir(pegar("#no-sentinel"), cena.value === "sentinel");
    for (const g of figura.querySelectorAll("[data-desenho]")) {
      exibir(g, g.dataset.desenho === quadro.value);
    }
    pegar("#no-verde").hidden = !quadro.value;
    pegar("#no-verde span").textContent = teste ? "Ligada ao parque" : "Vegetação";
    pegar("#no-roxo").hidden = !teste;
    pegar("#no-desc").textContent = cena.selectedOptions[0].text + ". " +
      quadro.selectedOptions[0].text + ". Norte para cima. " + (pegar("#no-pixels").getAttribute("display") === "inline" ? "Células de 20 m." : "Quadrado de 200 m de lado.");
  }
  botoes.forEach(b => b.addEventListener("click", () => escolher(b)));
  cena.onchange = quadro.onchange = desenhar;
  escolher(botoes[0]);
  pegar(".no-controles").hidden = false;
})();
