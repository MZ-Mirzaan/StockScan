document.addEventListener("DOMContentLoaded", () => {
    const input = document.getElementById("barcodeInput");
    const form = document.getElementById("barcodeForm");
    const button = document.getElementById("searchButton");
    const message = document.getElementById("searchMessage");
    const results = document.getElementById("searchResults");
    const historyList = document.getElementById("historyList");
    const clearButton = document.getElementById("clearHistory");

    input.focus();

    function el(tag, className, text) {
        const node = document.createElement(tag);
        if (className) node.className = className;
        if (text !== undefined) node.textContent = text;
        return node;
    }

    function showMessage(text, isError = false) {
        message.hidden = false;
        message.className = "search-message" + (isError ? " error" : "");
        message.textContent = text;
    }

    function hideMessage() {
        message.hidden = true;
        message.textContent = "";
    }

    function renderProduct(product) {
        results.replaceChildren();
        results.hidden = false;
        const card = el("div", "product-result");
        const heading = el("div", "result-heading");
        heading.append(el("span", "result-label", "PRODUCT INFORMATION"));
        heading.append(el("span", "result-source", "Open Food Facts"));
        card.append(heading);

        const body = el("div", "result-body");
        if (product.image) {
            try {
                const url = new URL(product.image);
                if (url.protocol === "https:") {
                    const image = el("img", "product-image");
                    image.src = url.href;
                    image.alt = product.name || "Product image";
                    image.loading = "eager";
                    image.decoding = "async";
                    body.append(image);
                }
            } catch (_) { /* Ignore invalid image URLs. */ }
        }

        const details = el("div", "product-details");
        details.append(el("h3", "product-name", product.name));
        details.append(el("p", "product-barcode", `Barcode: ${product.barcode}`));
        if (product.brand) details.append(el("p", "product-meta", `Brand: ${product.brand}`));
        if (product.quantity) details.append(el("p", "product-meta", `Quantity: ${product.quantity}`));
        if (product.categories) details.append(el("p", "product-meta", `Categories: ${product.categories}`));
        details.append(el("p", "external-notice",
            "Product details are supplied by Open Food Facts and may be incomplete or user-contributed."));
        body.append(details);
        card.append(body);
        const priceSection = el("section", "price-section");
        priceSection.append(el("h4", "price-section-title", "UK price observations"));
        priceSection.append(el("p", "price-loading", "Checking Open Prices..."));
        card.append(priceSection);
        results.append(card);
        loadUkPrices(product.barcode, priceSection);
    }

    async function loadUkPrices(barcode, container) {
        try {
            const response = await fetch(`/api/prices/${encodeURIComponent(barcode)}`);
            const data = await response.json();
            if (!response.ok || !data.success) throw new Error(data.message || "Price information is unavailable.");
            container.replaceChildren();
            container.append(el("h4", "price-section-title", "UK price observations"));
            if (!data.prices.length) {
                container.append(el("p", "price-empty", data.message));
            } else {
                const list = el("div", "price-list");
                data.prices.forEach(item => {
                    const row = el("div", "price-row");
                    const main = el("div", "price-main");
                    main.append(el("strong", "price-amount",
                        new Intl.NumberFormat("en-GB", {style:"currency",currency:"GBP"}).format(item.price)));
                    main.append(el("span", "price-retailer", item.retailer));
                    const meta = el("div", "price-meta");
                    meta.append(el("span", "", item.location));
                    meta.append(el("span", "", item.date || "Date not specified"));
                    if (item.discounted) meta.append(el("span", "price-discount", "Recorded as discounted"));
                    row.append(main, meta);
                    list.append(row);
                });
                container.append(list);
            }
            container.append(el("p", "price-disclaimer",
                "Crowdsourced observations from Open Prices, not guaranteed current shelf prices."));
        } catch (error) {
            container.replaceChildren();
            container.append(el("h4", "price-section-title", "UK price observations"));
            container.append(el("p", "price-empty", error.message));
        }
    }

    function renderNotFound(text) {
        results.replaceChildren();
        results.hidden = false;
        const card = el("div", "not-found-card");
        card.append(el("div", "not-found-title", "Product not found"));
        card.append(el("p", "product-meta", text));
        results.append(card);
    }

    async function loadHistory() {
        try {
            const response = await fetch("/api/history");
            const data = await response.json();
            if (!response.ok || !data.success) throw new Error(data.message || "History unavailable");
            historyList.replaceChildren();

            if (!data.history.length) {
                const empty = el("div", "empty-history");
                empty.append(el("h3", "", "No recent searches"));
                empty.append(el("p", "", "Your lookup history will appear here."));
                historyList.append(empty);
                return;
            }

            data.history.forEach(item => {
                const row = el("div", "history-row");
                row.append(el("div", "history-icon", "▦"));
                const details = el("div", "history-details");
                details.append(el("strong", "", item.name));
                details.append(el("span", "", item.barcode));
                const meta = el("div", "history-meta");
                const sourceLabels = {
                    open_food_facts: "Open Food Facts",
                    not_found: "Not found",
                    api_error: "API unavailable"
                };
                meta.append(el("span", "history-source", sourceLabels[item.source] || item.source));
                meta.append(el("span", "history-time", item.looked_up_at));
                row.append(details, meta);
                historyList.append(row);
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
        button.disabled = true;
        button.textContent = "Searching...";

        try {
            const response = await fetch("/api/search", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ barcode })
            });
            const data = await response.json();
            if (!response.ok || !data.success) throw new Error(data.message || "Search failed.");

            if (data.found) {
                renderProduct(data.product);
                showMessage("Product found through Open Food Facts.");
            } else {
                renderNotFound(data.message);
                showMessage("Search completed. No matching product was found.");
            }
            await loadHistory();
        } catch (error) {
            showMessage(error.message, true);
            await loadHistory();
        } finally {
            button.disabled = false;
            button.innerHTML = 'Search <span>↵</span>';
            input.focus();
        }
    });

    clearButton.addEventListener("click", async () => {
        if (!confirm("Clear all lookup history?")) return;
        try {
            const response = await fetch("/api/history/clear", { method: "DELETE" });
            const data = await response.json();
            if (!response.ok || !data.success) throw new Error(data.message || "Could not clear history.");
            await loadHistory();
            showMessage("Lookup history cleared.");
        } catch (error) {
            showMessage(error.message, true);
        }
        input.focus();
    });

    loadHistory();
});
