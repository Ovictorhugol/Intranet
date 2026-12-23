const busca = document.querySelector("#busca");
if (busca) {
    const itens = [...document.querySelectorAll("[data-item]")];
    const ordem = document.querySelector("#ordem");
    const situacao = document.querySelector("#status");
    const grupos = document.querySelectorAll("button[data-grupo]");
    const normalizar = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
    let grupo = "";
    function filtrar() {
        const termo = normalizar(busca.value.trim());
        let total = 0;
        for (const item of itens) {
            const conteudo = normalizar(item.textContent + " " + (item.getAttribute("href") || ""));
            item.hidden = Boolean((grupo && item.dataset.grupo !== grupo) || !conteudo.includes(termo));
            if (!item.hidden) total++;
        }
        document.querySelector("#vazio").hidden = total > 0;
        document.querySelector("#contagem").textContent = total + (total === 1 ? " link" : " links");
    }
    busca.addEventListener("input", filtrar);
    for (const botao of grupos) botao.addEventListener("click", () => {
        grupo = botao.dataset.grupo;
        for (const b of grupos) b.setAttribute("aria-pressed", String(b === botao));
        filtrar();
    });
    situacao?.addEventListener("change", () => {grupo = situacao.value; filtrar();});
    ordem?.addEventListener("change", () => {
        const sinal = ordem.value === "za" ? -1 : 1;
        itens.sort((a,b) => sinal * a.dataset.nome.localeCompare(b.dataset.nome, "pt-BR"));
        document.querySelector("#cards").append(...itens);
    });
    filtrar();
}
const cadastro = document.querySelector("#cadastro");
if (cadastro) {
    function atualizar() {
        const valor = nome => cadastro.elements.namedItem(nome).value.trim();
        const nome = valor("nome") || "Nome do link";
        document.querySelector("#nome").textContent = nome;
        document.querySelector("#descricao").textContent = valor("descricao") || "Descrição do serviço";
        document.querySelector("#categoria").textContent = (valor("categoria") || "Categoria") + (valor("publico")==="ti" ? " · Só TI" : "");
        const logo = document.querySelector("#logo");
        logo.textContent = nome.slice(0,2).toUpperCase();
        if (valor("icone")) {
            const img = new Image(36,36);
            img.alt = "";
            img.src = "/links/icones/" + encodeURIComponent(valor("icone")) + ".png";
            logo.replaceChildren(img);
        }
    }
    cadastro.addEventListener("input", atualizar);
    atualizar();
}
