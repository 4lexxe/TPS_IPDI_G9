(() => {
    const { styles, seasons } = window.sanPedroPaletas;
    const formattedNumber = new Intl.NumberFormat("es-AR", { maximumFractionDigits: 2 });
    const layers = overlaysTree.flatMap(({ label, layer }) => {
        const match = /^Sentinel2_SanPedro_([A-Z]+)_([A-Z]+)$/.exec(label);
        if (!match || !styles[match[1]]) return [];
        return [{ layer, index: match[1], season: match[2] }];
    }).sort((left, right) =>
        Number(map.getPane(right.layer.options.pane).style.zIndex) -
        Number(map.getPane(left.layer.options.pane).style.zIndex)
    );

    const legend = L.control({ position: "bottomleft" });
    legend.onAdd = () => {
        const panel = L.DomUtil.create("section", "index-legend");
        panel.setAttribute("aria-label", "Leyenda del índice");
        L.DomEvent.disableClickPropagation(panel);
        L.DomEvent.disableScrollPropagation(panel);
        return panel;
    };
    legend.addTo(map);
    const panel = legend.getContainer();

    function updateLegend() {
        const visible = layers.find(({ layer }) => map.hasLayer(layer));
        panel.hidden = !visible;
        if (!visible) {
            panel.replaceChildren();
            return;
        }

        const { limits, colors } = styles[visible.index];
        const title = document.createElement("h2");
        title.textContent = visible.index + " · " + seasons[visible.season] + " 2025";
        const list = document.createElement("ul");
        colors.forEach((color, i) => {
            const row = document.createElement("li");
            const swatch = document.createElement("span");
            swatch.className = "index-legend-swatch";
            swatch.style.backgroundColor = color;
            swatch.setAttribute("aria-hidden", "true");
            const upper = (i === colors.length - 1 ? "" : "< ") + formattedNumber.format(limits[i + 1]);
            row.append(swatch, formattedNumber.format(limits[i]) + " a " + upper);
            list.append(row);
        });
        panel.replaceChildren(title, list);
    }

    map.on("overlayadd overlayremove", updateLegend);
    updateLegend();
})();
