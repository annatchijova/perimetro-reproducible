"use strict";
const field = id => document.getElementById(id);
const map = field("map");
const printButton = field("print");
const radians = Math.PI / 180;
const earth = 6371008.8;
function draw(tag, attrs, content) {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    if (content !== undefined) node.textContent = content;
    map.append(node);
    return node;
}
function refresh() {
    map.replaceChildren();
    field("details").textContent = "";
    printButton.disabled = true;
    if (!field("controls").checkValidity() || typeof streets === "undefined") {
        field("error").textContent = typeof streets === "undefined"
            ? "Falta calles.js. Extraé todos los archivos en la misma carpeta."
            : "Revisá el centro (latitud −34,72 a −34,51 y longitud −58,54 a −58,32) y el radio (1 a 100.000 m).";
        return;
    }
    const lat = field("lat").valueAsNumber, lon = field("lon").valueAsNumber;
    const radius = field("radius").valueAsNumber;
    const scale = 270 / radius, phi = lat * radians;
    // Spherical azimuthal equidistant projection centered on the input.
    function project([lng, latitude]) {
        const delta = (lng - lon) * radians, angle = latitude * radians;
        const east = Math.cos(angle) * Math.sin(delta);
        const north = Math.cos(phi)*Math.sin(angle) - Math.sin(phi)*Math.cos(angle)*Math.cos(delta);
        const dot = Math.sin(phi)*Math.sin(angle) + Math.cos(phi)*Math.cos(angle)*Math.cos(delta);
        const length = Math.hypot(east, north);
        const factor = length ? scale * earth * Math.atan2(length, dot) / length : 0;
        return [400 + east * factor, 360 - north * factor];
    }
    let path = "";
    const labels = new Map(), placed = [];
    for (const [name, coords] of streets) {
        const points = coords.map(project);
        if (points.every(([x])=>x<0) || points.every(([x])=>x>800) ||
            points.every(([,y])=>y<0) || points.every(([,y])=>y>720)) continue;
        path += points.map(([x,y],i)=>(i?"L":"M")+x.toFixed(2)+" "+y.toFixed(2)).join("");
        const [x,y] = points[Math.floor(points.length/2)];
        if (x>100 && x<700 && y>35 && y<660 && !labels.has(name) &&
            placed.every(([px,py])=>Math.abs(x-px)>150 || Math.abs(y-py)>26)) {
            labels.set(name,[x,y]);
            placed.push([x,y]);
        }
    }
    field("error").textContent = path ? "" : "Este encuadre no contiene calles del conjunto de datos.";
    draw("path",{d:path,fill:"none",stroke:"#a3aeb1","stroke-width":1.6});
    draw("circle",{cx:400,cy:360,r:270,fill:"#40a7a0","fill-opacity":0.08,stroke:"#00625f","stroke-width":3});
    for (const [name,[x,y]] of labels) draw("text",{x,y,"text-anchor":"middle","font-size":11,stroke:"white","stroke-width":3,"paint-order":"stroke"},name);
    draw("path",{d:"M389 360h22 M400 349v22",stroke:"#172b37","stroke-width":3});
    draw("rect",{x:10,y:668,width:165,height:46,fill:"white"});
    draw("path",{d:"M20 690v6h135v-6",stroke:"black",fill:"none","stroke-width":2});
    draw("text",{x:20,y:687},(radius/2)+" m");
    draw("text",{x:736,y:32,"font-weight":"bold"},"N ↑");
    field("details").textContent = "CABA · Radio " + radius + " m · Centro WGS84 (" + lat + ", " + lon + ")";
    printButton.disabled = false;
}
field("controls").addEventListener("input",refresh);
field("controls").addEventListener("submit",event=>event.preventDefault());
printButton.addEventListener("click",()=>window.print());
refresh();
