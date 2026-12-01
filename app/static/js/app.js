
document.addEventListener("DOMContentLoaded", () => {
    const input = document.getElementById("barcodeInput");
    const form = document.getElementById("barcodeForm");
    const button = document.getElementById("searchButton");
    const message = document.getElementById("searchMessage");
    const results = document.getElementById("searchResults");
    const historyList = document.getElementById("historyList");
    const clearButton = document.getElementById("clearHistory");

    input.focus();

    function createElement(tag, className, text) {
        const element = document.createElement(tag);

        if (className) element.className = className;
        if (text !== undefined) element.textContent = text;

        return element;
    }

    function showMessage(text, isError = false) {
        message.hidden = false;
        message.className = "search-message";

        if (isError) message.classList.add("error");

        message.textContent = text;
    }

    function hideMessage() {
        message.hidden = true;
        message.textContent = "";
    }

    function showLoading(loading) {
        button.disabled = loading;
        button.textContent = loading ? "Searching..." : "Search";
    }

    function renderProduct(product, source) {
        results.replaceChildren();
        results.hidden = false;

        const card = createElement("div", "product-result");
        const heading = createElement("div", "result-heading");

        heading.appendChild(
            createElement("span", "result-label",
                source === "local"
                    ? "LOCAL STORE PRODUCT"
                    : "EXTERNAL PRODUCT INFORMATION"
            )
        );

        heading.appendChild(
            createElement("span", "result-source",
                source === "local" ? "SQL Server" : "Open Food Facts"
            )
        );

        card.appendChild(heading);

        const body = createElement("div", "result-body");

        if (product.image) {
            try {
                const imageUrl = new URL(product.image);

                if (imageUrl.protocol === "https:") {
                    const image = createElement("img", "product-image");
                    image.src = imageUrl.href;
                    image.alt = product.name || "Product image";
                    image.loading = "eager";
                    image.decoding = "async";
                    body.appendChild(image);
                }
            } catch {
                // Ignore invalid image URLs
            }
        }

        const details = createElement("div", "product-details");

        details.appendChild(
            createElement("h3", "product-name", product.name)
        );

        details.appendChild(
            createElement("p", "product-barcode",
                `Barcode: ${product.barcode}`
            )
        );

        if (source === "local") {
            const price = createElement(
                "div",
                "product-price",
                `£${Number(product.retail_price).toFixed(2)}`
            );

            details.appendChild(price);

            details.appendChild(
                createElement("p", "product-meta",
                    `Product code: ${product.product_code}`
                )
            );
        } else {
            if (product.brand) {
                details.appendChild(
                    createElement("p", "product-meta",
                        `Brand: ${product.brand}`
                    )
                );
            }

            if (product.quantity) {
                details.appendChild(
                    createElement("p", "product-meta",
                        `Quantity: ${product.quantity}`
                    )
                );
            }

            if (product.categories) {
                details.appendChild(
                    createElement("p", "product-meta",
                        `Categories: ${product.categories}`
                    )
                );
            }

            details.appendChild(
                createElement("p", "external-notice",
                    "This information comes from an external source. It has not been saved to your store database."
                )
            );
        }

        body.appendChild(details);
        card.appendChild(body);
        results.appendChild(card);
    }

    function renderNotFound(text) {
        results.replaceChildren();
        results.hidden = false;

        const card = createElement("div", "not-found-card");

        card.appendChild(
            createElement("div", "not-found-title", "Product not found")
        );

        card.appendChild(
            createElement("p", "product-meta", text)
        );

        results.appendChild(card);
    }

    async function loadHistory() {
        try {
            const response = await fetch("/api/history");
            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || "History unavailable");
            }

            historyList.replaceChildren();

            if (!data.history.length) {
                const empty = createElement("div", "empty-history");

                empty.appendChild(
                    createElement("h3", "", "No recent searches")
                );

                empty.appendChild(
                    createElement("p", "", "Your lookup history will appear here.")
                );

                historyList.appendChild(empty);
                return;
            }

            data.history.forEach(item => {
                const row = createElement("div", "history-row");

                const icon = createElement("div", "history-icon", "▦");

                const details = createElement("div", "history-details");

                details.appendChild(
                    createElement("strong", "", item.name)
                );

                details.appendChild(
                    createElement("span", "", item.barcode)
                );

                const meta = createElement("div", "history-meta");

                meta.appendChild(
                    createElement("span", "history-source", item.source)
                );

                meta.appendChild(
                    createElement("span", "history-time", item.looked_up_at)
                );

                row.appendChild(icon);
                row.appendChild(details);
                row.appendChild(meta);

                historyList.appendChild(row);
            });

        } catch (error) {
            console.error("History loading failed:", error);
        }
    }

    form.addEventListener("submit", async event => {
        event.preventDefault();

        const barcode = input.value.trim();

        if (!barcode) {
            showMessage("Please enter or scan a barcode.", true);
            input.focus();
            return;
        }

        hideMessage();
        results.hidden = true;
        showLoading(true);

        try {
            const response = await fetch("/api/search", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ barcode })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || "Search failed.");
            }

            if (data.found) {
                renderProduct(data.product, data.source);
                showMessage(
                    data.source === "local"
                        ? "Product found in your store database."
                        : "Product found through Open Food Facts."
                );
            } else {
                renderNotFound(data.message);
            }

            await loadHistory();

        } catch (error) {
            showMessage(error.message, true);
        } finally {
            showLoading(false);
            input.focus();
        }
    });

    clearButton.addEventListener("click", async () => {
        if (!confirm("Clear all lookup history?")) return;

        try {
            const response = await fetch("/api/history/clear", {
                method: "DELETE"
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.message || "Could not clear history.");
            }

            await loadHistory();
            showMessage("Lookup history cleared.");

        } catch (error) {
            showMessage(error.message, true);
        }

        input.focus();
    });

    loadHistory();
});
