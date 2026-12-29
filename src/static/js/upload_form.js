/*
 * Upload form: replaces the browser's native file field, whose texts
 * follow the browser language, by the site's translated button. Shows the
 * chosen file name and also accepts a file dropped on the box.
 */
(function () {
    "use strict";

    const form = document.querySelector(".upload-form");
    if (!form) {
        return;
    }
    const input = form.querySelector(".file-input");
    const picker = form.querySelector(".file-picker");
    const fileName = form.querySelector(".file-name");

    function showFileName() {
        const file = input.files && input.files[0];
        fileName.textContent = file ? file.name : fileName.dataset.empty;
        fileName.classList.toggle("selected", Boolean(file));
    }

    input.addEventListener("change", showFileName);

    ["dragenter", "dragover"].forEach(function (type) {
        picker.addEventListener(type, function (event) {
            event.preventDefault();
            picker.classList.add("dragging");
        });
    });
    ["dragleave", "drop"].forEach(function (type) {
        picker.addEventListener(type, function () {
            picker.classList.remove("dragging");
        });
    });
    picker.addEventListener("drop", function (event) {
        event.preventDefault();
        if (event.dataTransfer && event.dataTransfer.files.length) {
            input.files = event.dataTransfer.files;
            showFileName();
        }
    });

    form.classList.add("enhanced");
    // The browser may keep a file chosen before going back to this page
    showFileName();
})();
