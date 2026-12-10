# Delimitación reproducible de un radio

[简体中文（使用说明）](README.zh-CN.md)

Anexo técnico para pedir una delimitación operativa, sin convertir una estimación cartográfica en una decisión jurídica. No hay direcciones, expediente, paradas reales ni datos personales en este repositorio.

## Instrucciones sin terminal

Abrí la [aplicación en Vercel](https://perimetro-reproducible.vercel.app) y pegá una dirección, por ejemplo **Av. Corrientes 1234**. Elegí **Buscar dirección**, ajustá el radio en metros y usá **Imprimir / guardar PDF**. En el diálogo del navegador elegí **Guardar como PDF** y papel A4 vertical. [Guía paso a paso](https://perimetro-reproducible.vercel.app/instrucciones.html).

**SOLO VALIDO CON CALLES EXISTENTES.** La búsqueda comprueba el nombre completo y el rango de alturas de cada lado de la cuadra según el callejero local. Admite mayúsculas, tildes y la abreviatura «Av.». El centro es el punto medio aproximado del tramo. Una altura dentro del rango no acredita la existencia de una puerta.

Personas incompetentes que cargan mal las direcciones recibirán un mensaje de la página personalizado. Al buscar una calle inventada, una altura sin coincidencia o una dirección ambigua, se abre automáticamente la impresión de una sola hoja con la dirección ingresada y el motivo. Podés cancelarla, corregir la dirección y volver a buscar.

**Prompt simplificado del pedido original**

> Buscá una dirección en calles reales de CABA, dibujá un radio en metros y exportá el mapa a PDF. Si la dirección es inválida, imprimí una hoja de error.

## Dibujar e imprimir un radio en CABA

Descargá el repositorio con **Code → Download ZIP**, extraelo completo y abrí **index.html** con tu navegador. Funciona sin conexión. El ejemplo inicial usa un punto cercano al Obelisco.

1. Ingresá la latitud y la longitud del centro en grados decimales WGS84. Podés copiarlas de tu fuente cartográfica.
2. Escribí el radio en metros. El círculo se actualiza sobre las calles y la cruz marca el centro. La barra del plano indica la escala.
3. Elegí **Imprimir / guardar PDF**. Seleccioná papel A4 vertical, desactivá los encabezados y pies del navegador y elegí tu impresora o **Guardar como PDF**.

Podés abrir directamente el [plano de ejemplo de 500 m](ejemplo-caba.pdf). La herramienta mide desde un punto en línea recta sobre un modelo esférico aproximado. Para repetir el dibujo, usá la misma versión del repositorio, el centro y el radio impresos. El archivo PDF puede variar entre navegadores.

## Licencia y colores

La MIT es una licencia de software libre. Podés usar, copiar, modificar y distribuir el código, incluso comercialmente. Conservá el aviso de autoría y la licencia en las copias o porciones sustanciales del código. El software se entrega sin garantía. [Texto de la licencia MIT](LICENSE).

Si no te gustan los colores, podés cambiarlos en tu copia o pedirle a una IA que lo haga. Elegí el tono y copiá su código HEX exacto. Hasta el color puede quedar por escrito. [Selector de colores HTML](https://htmlcolorcodes.com/es/).

> En mi copia del mapa, cambiá el borde del círculo al color exacto `#CC5500`.

Reemplazá `#CC5500` por el código que elegiste.

El mapa incluye una copia del callejero del Gobierno de la Ciudad Autónoma de Buenos Aires, con nombres y coordenadas redondeadas a seis decimales. Los datos se distribuyen bajo su propia licencia. [Fuente: Buenos Aires Data, Calles](https://data.buenosaires.gob.ar/dataset/calles) · [CC BY 2.5 Argentina](https://creativecommons.org/licenses/by/2.5/ar/).

[README técnico](README-TECNICO.md) · [Letra de la canción](LETRA.md)

## Sin terminal
Abrí un [PDF ya generado](pedido-de-precision.pdf), o seguí [las instrucciones y el prompt para ChatGPT](SIN-TERMINAL.md). El [PDF de demostración](demostracion-sintetica.pdf) muestra tres puntos ficticios.

## Con terminal (Linux)
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python perimetro.py pedido.json --pdf pedido-de-precision.pdf --json pedido-resultado.json
.venv/bin/python perimetro.py demo.json --pdf demostracion-sintetica.pdf --json demo-resultado.json
.venv/bin/python -m unittest -v
```

## Qué mide y qué no mide
- Coordenadas WGS84 explícitas; Haversine con un radio terrestre de 6.371.008,8 m, como **modelo esférico aproximado**, no como criterio oficial. Sin geocodificación, consultas de red ni distancias por calles.
- Para una ubicación concreta se comparan los metros antes de redondear. Con un margen declarado (incertidumbre del centro + incertidumbre del punto + margen del modelo), solo se etiqueta interior/exterior *hipotético* si el intervalo completo queda de un lado. Si falta el margen o el intervalo toca el límite, **ABSTAIN**. El margen no se valida ni certifica. El alcance jurídico siempre queda en ABSTAIN.
- Las paradas se pueden evaluar como puntos, pero un punto no representa un recorrido de colectivo. La herramienta no busca rutas ni determina excepciones.
- Los hashes SHA-256 del JSON de entrada y del script identifican los insumos exactos. No certifican identidades ni el origen de las coordenadas. Las referencias de los puntos quedan en el JSON de salida.

Para un cálculo **privado**, copiá la estructura de demo.json, cambiá modo a privado y reemplazá los datos con coordenadas y fuentes documentadas; dejá la incertidumbre como null si no está documentada. Conservá la entrada y las salidas fuera de Git. Nunca subas a un repositorio público el proveído, el descargo, el archivo de entrada real ni sus resultados.
