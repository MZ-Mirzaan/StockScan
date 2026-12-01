
document.addEventListener("DOMContentLoaded", () => {
    const dateElement = document.getElementById("currentDate");

    if (dateElement) {
        dateElement.textContent = new Date().toLocaleDateString(
            undefined,
            {
                weekday: "long",
                year: "numeric",
                month: "long",
                day: "numeric"
            }
        );
    }

    const barcodeInput = document.getElementById("barcodeInput");
    const searchButton = document.getElementById("searchButton");

    function searchBarcode() {
        const barcode = barcodeInput.value.trim();

        if (!barcode) {
            barcodeInput.focus();
            return;
        }

        alert("Barcode search will be connected in the next development stage.");
    }

    searchButton.addEventListener("click", searchBarcode);

    barcodeInput.addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
            searchBarcode();
        }
    });
});
