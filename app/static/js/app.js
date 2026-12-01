
document.addEventListener("DOMContentLoaded", () => {
    const input = document.getElementById("barcodeInput");
    const form = document.getElementById("barcodeForm");
    const button = document.getElementById("searchButton");
    const message = document.getElementById("searchMessage");
    const clearButton = document.getElementById("clearHistory");

    // Automatically focus barcode input
    input.focus();

    // Handle search submission
    form.addEventListener("submit", (event) => {
        event.preventDefault();

        const barcode = input.value.trim();

        message.hidden = false;
        message.className = "search-message";

        if (!barcode) {
            message.textContent = "Please enter or scan a barcode.";
            message.classList.add("error");
            input.focus();
            return;
        }

        // Actual lookup will be implemented next
        message.textContent = "Barcode lookup is being connected.";
    });

    // Clear the barcode input
    clearButton.addEventListener("click", () => {
        input.value = "";
        message.hidden = true;
        input.focus();
    });
});
