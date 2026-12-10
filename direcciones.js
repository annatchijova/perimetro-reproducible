"use strict";
function normalizeStreet(name) {
    return name.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toUpperCase()
        .replace(/[.,]/g, " ").replace(/\bAVENIDA\b/g, "AV").trim().replace(/\s+/g, " ");
}
function findBlock(query) {
    const parts = query.trim().match(/^(.+?)\s+(\d+)$/);
    if (!parts || Number(parts[2]) < 1) return {error:"Ingresá el nombre de la calle seguido de la altura."};
    const name = normalizeStreet(parts[1]), height = Number(parts[2]);
    const hits = [];
    let known = false;
    streetRanges.forEach(([official, code, leftStart, leftEnd, rightStart, rightEnd], index) => {
        const [label, points] = streets[index];
        const aliases = [normalizeStreet(label), normalizeStreet(official)];
        if (!aliases.some(alias => alias === name || alias.replace(/^AV | AV$/g, "") === name)) return;
        known = true;
        const contains = (start,end) => start > 0 && end > 0 &&
            height >= Math.min(start,end) && height <= Math.max(start,end) &&
            (start%2 !== end%2 || height%2 === start%2);
        if (contains(leftStart,leftEnd) || contains(rightStart,rightEnd)) hits.push({label,points});
    });
    if (!hits.length) return {error:known ? "La altura queda fuera de los rangos registrados para esa calle." : "La calle o avenida no figura con ese nombre en el callejero de CABA."};
    if (hits.length !== 1) return {error:"La dirección coincide con varios tramos. Usá coordenadas documentadas."};
    const {label,points} = hits[0];
    // Place the estimate halfway along the street segment, including curved blocks.
    const lengths = points.slice(1).map(([x,y],i) => Math.hypot((x-points[i][0])*Math.cos(y*radians), y-points[i][1]));
    let remaining = lengths.reduce((a,b)=>a+b,0)/2;
    for (const [i,length] of lengths.entries()) {
        if (remaining <= length && length > 0) {
            const interpolate = axis => points[i][axis]+(points[i+1][axis]-points[i][axis])*remaining/length;
            return {label:label+" "+height, lon:interpolate(0), lat:interpolate(1)};
        }
        remaining -= length;
    }
    return {error:"El tramo carece de geometría utilizable."};
}
const address = field("address"), result = field("address-result");
const addressForm = field("address-form"), sheet = field("invalid-sheet");
function clearAddress() {
    sheet.hidden = true;
    result.textContent = "";
    address.removeAttribute("aria-invalid");
}
function pending() {
    clearAddress();
    document.body.classList.add("pending");
    printButton.disabled = true;
}
address.addEventListener("input",pending);
for (const id of ["lat","lon"]) field(id).addEventListener("input",()=>{
    address.value = "";
    clearAddress();
    document.body.classList.remove("pending");
});
field("controls").addEventListener("input",()=>{
    if (document.body.classList.contains("pending")) printButton.disabled = true;
});
addressForm.addEventListener("submit",event=>{
    event.preventDefault();
    pending();
    if (typeof streetRanges === "undefined" || typeof streets === "undefined" || streetRanges.length !== streets.length) {
        field("search-status").textContent = "No se cargó el callejero completo. Recargá la página.";
        return;
    }
    const match = findBlock(address.value);
    field("search-status").textContent = "";
    if (match.error) {
        address.setAttribute("aria-invalid","true");
        field("reason").textContent = match.error;
        field("attempt").textContent = address.value.trim() || "(vacía)";
        sheet.hidden = false;
        window.print();
        return;
    }
    document.body.classList.remove("pending");
    field("lat").value = match.lat.toFixed(6);
    field("lon").value = match.lon.toFixed(6);
    result.textContent = match.label+" · Centro aproximado en el punto medio de la cuadra.";
    refresh();
});
