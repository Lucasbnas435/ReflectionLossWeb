/*
 * Dynamic Reflection Loss graph.
 *
 * When the slider moves or the thickness range changes, it requests only the
 * new graph image from the server (rendered by Matplotlib) and swaps the
 * <img>, without reloading the page. It also keeps the download link and the
 * address bar URL up to date.
 */
(function () {
    "use strict";

    const form = document.getElementById("dynamic-graph-form");
    if (!form) {
        return;
    }

    // Same limit validated by the server (comes from the template)
    const MAX_THICKNESS_MM = Number(form.dataset.maxThickness);
    // Resolutions offered to the browser according to the screen density
    const IMAGE_SCALES = form.dataset.imageScales.split(",");
    // Texts in the page language (translated by the template)
    const TEXTS = {
        thickness: form.dataset.textThickness,
        enterRange: form.dataset.textEnterRange,
        limits: form.dataset.textLimits,
        minNotSmaller: form.dataset.textMinNotSmaller,
        imageError: form.dataset.textImageError,
    };

    const slider = form.elements["thickness"];
    const minField = form.elements["slider_min"];
    const maxField = form.elements["slider_max"];
    const thicknessText = document.getElementById("thickness-text");
    const image = document.getElementById("graph-image");
    const downloadLink = document.getElementById("download-link");
    const imageDownloadLink = document.getElementById("image-download-link");
    const message = document.getElementById("graph-message");
    const updateButton = document.getElementById("update-button");

    // With JavaScript the graph is updated automatically
    updateButton.hidden = true;

    function showError(text) {
        message.textContent = text;
        message.hidden = !text;
    }

    // Same format shown by the server (e.g. "3.0" instead of "3")
    function formatThickness(value) {
        const number = Number(value);
        return Number.isInteger(number) ? number.toFixed(1) : String(number);
    }

    function updateThicknessText() {
        thicknessText.textContent = TEXTS.thickness.replace(
            "{thickness}",
            formatThickness(slider.value)
        );
    }

    function currentParameters() {
        return new URLSearchParams({
            slider_min: minField.value,
            slider_max: maxField.value,
            thickness: slider.value,
        });
    }

    function updateGraph() {
        const parameters = currentParameters();
        image.classList.add("loading");
        // If the slider changes again before the end, the browser drops the
        // previous request and shows only the latest image
        const imageUrl = form.dataset.imageUrl + "?" + parameters;
        image.srcset = IMAGE_SCALES.map(function (scale) {
            return imageUrl + "&scale=" + scale + " " + scale + "x";
        }).join(", ");
        image.src = imageUrl;
        downloadLink.href =
            form.dataset.downloadUrl +
            "?" +
            new URLSearchParams({ thickness: slider.value });
        imageDownloadLink.href = imageUrl + "&download=1";
        history.replaceState(
            null,
            "",
            form.dataset.pageUrl + "?" + parameters + "#graph"
        );
        updateLanguageLinks(parameters);
    }

    // The language button must open the page with the current thickness and
    // range
    function updateLanguageLinks(parameters) {
        document.querySelectorAll("a.language-option").forEach(function (link) {
            const linkParameters = new URLSearchParams(parameters);
            linkParameters.set("lang", link.dataset.lang);
            link.href = form.dataset.pageUrl + "?" + linkParameters;
        });
    }

    function applyRange() {
        const minimum = parseFloat(minField.value);
        const maximum = parseFloat(maxField.value);
        if (!Number.isFinite(minimum) || !Number.isFinite(maximum)) {
            showError(TEXTS.enterRange);
            return false;
        }
        if (minimum <= 0 || maximum > MAX_THICKNESS_MM) {
            showError(TEXTS.limits);
            return false;
        }
        if (minimum >= maximum) {
            showError(TEXTS.minNotSmaller);
            return false;
        }
        const thickness = Math.min(
            Math.max(parseFloat(slider.value), minimum),
            maximum
        );
        slider.min = minimum;
        slider.max = maximum;
        slider.value = thickness;
        return true;
    }

    function updateRangeAndGraph() {
        if (applyRange()) {
            updateThicknessText();
            updateGraph();
        }
    }

    image.addEventListener("load", function () {
        image.classList.remove("loading");
        showError("");
    });

    image.addEventListener("error", function () {
        image.classList.remove("loading");
        showError(TEXTS.imageError);
    });

    // The text follows the drag; the image is updated when the slider is
    // released
    slider.addEventListener("input", updateThicknessText);
    slider.addEventListener("change", updateGraph);

    minField.addEventListener("change", updateRangeAndGraph);
    maxField.addEventListener("change", updateRangeAndGraph);

    form.addEventListener("submit", function (event) {
        event.preventDefault();
        updateRangeAndGraph();
    });
})();
