/*
 * Gráfico de Perda por Reflexão dinâmico.
 *
 * Ao mover o slider ou alterar a faixa de espessuras, pede ao servidor apenas
 * a nova imagem do gráfico (gerada pelo Matplotlib) e troca o <img>, sem
 * recarregar a página. Também mantém atualizados o link de download e a URL
 * da barra de endereço.
 */
(function () {
    "use strict";

    const formulario = document.getElementById("form-grafico-dinamico");
    if (!formulario) {
        return;
    }

    // Mesmo limite validado pelo servidor (vem do template)
    const ESPESSURA_MAXIMA_MM = Number(formulario.dataset.espessuraMaxima);
    // Resoluções oferecidas ao navegador conforme a densidade da tela
    const ESCALAS_IMAGEM = formulario.dataset.escalasImagem.split(",");
    // Textos no idioma da página (vêm traduzidos do template)
    const TEXTOS = {
        espessura: formulario.dataset.textoEspessura,
        informeFaixa: formulario.dataset.textoInformeFaixa,
        limites: formulario.dataset.textoLimites,
        minimaMaior: formulario.dataset.textoMinimaMaior,
        erroImagem: formulario.dataset.textoErroImagem,
    };

    const slider = formulario.elements["espessura_amostra"];
    const campoMinimo = formulario.elements["inicio_slider"];
    const campoMaximo = formulario.elements["fim_slider"];
    const textoEspessura = document.getElementById("texto-espessura");
    const imagem = document.getElementById("imagem-grafico");
    const linkDownload = document.getElementById("link-download");
    const mensagem = document.getElementById("mensagem-grafico");
    const botaoAtualizar = document.getElementById("botao-atualizar");

    // Com JavaScript o gráfico é atualizado automaticamente
    botaoAtualizar.hidden = true;

    function mostrarErro(texto) {
        mensagem.textContent = texto;
        mensagem.hidden = !texto;
    }

    // Mesmo formato exibido pelo servidor (ex.: "3.0" em vez de "3")
    function formatarEspessura(valor) {
        const numero = Number(valor);
        return Number.isInteger(numero) ? numero.toFixed(1) : String(numero);
    }

    function atualizarTextoEspessura() {
        textoEspessura.textContent = TEXTOS.espessura.replace(
            "{espessura}",
            formatarEspessura(slider.value)
        );
    }

    function parametrosAtuais() {
        return new URLSearchParams({
            inicio_slider: campoMinimo.value,
            fim_slider: campoMaximo.value,
            espessura_amostra: slider.value,
        });
    }

    function atualizarGrafico() {
        const parametros = parametrosAtuais();
        imagem.classList.add("carregando");
        // Se o slider mudar de novo antes do fim, o navegador descarta a
        // requisição anterior e mostra apenas a imagem mais recente
        const urlImagem = formulario.dataset.urlImagem + "?" + parametros;
        imagem.srcset = ESCALAS_IMAGEM.map(function (escala) {
            return urlImagem + "&escala=" + escala + " " + escala + "x";
        }).join(", ");
        imagem.src = urlImagem;
        linkDownload.href =
            formulario.dataset.urlDownload +
            "?" +
            new URLSearchParams({ espessura_amostra: slider.value });
        history.replaceState(
            null,
            "",
            formulario.dataset.urlPagina + "?" + parametros + "#grafico"
        );
        atualizarLinksDeIdioma(parametros);
    }

    // O botão de idioma deve abrir a página com a espessura e a faixa atuais
    function atualizarLinksDeIdioma(parametros) {
        document.querySelectorAll("a.idioma-opcao").forEach(function (link) {
            const parametrosLink = new URLSearchParams(parametros);
            parametrosLink.set("lang", link.dataset.idioma);
            link.href = formulario.dataset.urlPagina + "?" + parametrosLink;
        });
    }

    function aplicarFaixa() {
        const minimo = parseFloat(campoMinimo.value);
        const maximo = parseFloat(campoMaximo.value);
        if (!Number.isFinite(minimo) || !Number.isFinite(maximo)) {
            mostrarErro(TEXTOS.informeFaixa);
            return false;
        }
        if (minimo <= 0 || maximo > ESPESSURA_MAXIMA_MM) {
            mostrarErro(TEXTOS.limites);
            return false;
        }
        if (minimo >= maximo) {
            mostrarErro(TEXTOS.minimaMaior);
            return false;
        }
        const espessura = Math.min(
            Math.max(parseFloat(slider.value), minimo),
            maximo
        );
        slider.min = minimo;
        slider.max = maximo;
        slider.value = espessura;
        return true;
    }

    function atualizarFaixaEGrafico() {
        if (aplicarFaixa()) {
            atualizarTextoEspessura();
            atualizarGrafico();
        }
    }

    imagem.addEventListener("load", function () {
        imagem.classList.remove("carregando");
        mostrarErro("");
    });

    imagem.addEventListener("error", function () {
        imagem.classList.remove("carregando");
        mostrarErro(TEXTOS.erroImagem);
    });

    // Texto acompanha o arraste; a imagem é atualizada ao soltar o slider
    slider.addEventListener("input", atualizarTextoEspessura);
    slider.addEventListener("change", atualizarGrafico);

    campoMinimo.addEventListener("change", atualizarFaixaEGrafico);
    campoMaximo.addEventListener("change", atualizarFaixaEGrafico);

    formulario.addEventListener("submit", function (evento) {
        evento.preventDefault();
        atualizarFaixaEGrafico();
    });
})();
