# Nuevas funcionalidades del generador local

Última actualización: 6 de diciembre de 2026.

## Fotos de producto desde Google Drive

- **Drive primero en Individual y Masivo.** El generador busca el PNG con el ID del producto en la carpeta **Master**, por ejemplo `54314.png`. Si el archivo falta o falla su carga, prueba la foto **0** del catálogo y luego la **1**.
- **El selector muestra la imagen cargada.** Si se usa una foto del catálogo como alternativa, queda seleccionada y **Google Drive (PNG no disponible)** se deshabilita. Al regenerar con la búsqueda predeterminada, el generador comprueba Drive otra vez y activa el PNG si ya está disponible. Las selecciones manuales guardadas se respetan.
- **PNG con transparencia y blancos originales.** Al usar un PNG de Drive, se deshabilitan los controles de eliminación de blancos de fondo e interiores.
- **Una conexión para ambos modos.** Reinicia `iniciar-mvp.cmd`, recarga con **Ctrl+F5** y vuelve a pulsar **Conectar con Google** en Masivo para autorizar la lectura de Drive. En los controles del producto, **Imagen cargada** indica qué fuente se usó.

## Generación masiva

- **Solo nuevos o con cambios.** El filtro incluye los grupos con estado **Ingresado** o **Cambio en Morado** que tienen formatos seleccionados. Lee la fila 2 para lunes a jueves y la fila 36 para viernes a domingo, en la misma columna del banner. Los grupos excluidos se desmarcan temporalmente. Al quitar el filtro vuelven a aparecer con sus formatos elegidos.
- **Estados visibles en las tarjetas.** Cada grupo muestra su estado de planilla y la celda de origen. **Ingresado** se resalta en morado oscuro con texto blanco y **Cambio en Morado** en lila claro. El contador distingue los grupos fuera del filtro.
- **Controles alineados.** Los botones de Google comparten espacio con el estado de conexión. Semana, ciclo y carga se alinean en una fila en pantallas amplias. El filtro queda junto al contador de banners y el botón de borrado, junto al alcance seleccionado.
- **Ediciones guardadas.** `localStorage` conserva zoom, posición por formato, ajustes del fondo blanco, foto del catálogo, título, nombre y precios por planilla, semana, ciclo, banner y producto. También recuerda si el banner usa precios de planilla o de catálogo. Las imágenes adjuntas quedan en la sesión.
- **Restablecer y borrar.** **Volver a ajustes por defecto** restaura el producto abierto con los precios de la fuente activa. **Borrar ajustes guardados** permite eliminar los datos del ciclo seleccionado o de todos los ciclos de Masivo, con confirmación. Los archivos descargados se conservan.

## Generación individual

- **Ajustes de imagen compartidos.** Los productos nuevos empiezan con el último zoom, posición por formato, selección de foto del catálogo y ajustes de fondo guardados en `localStorage`. La configuración se recupera al reabrir el generador.
- **Volver a ajustes por defecto.** Restablece los controles de imagen del producto abierto y borra los valores compartidos para las cargas siguientes.

## Composición y descarga

- **Foto sobre el portaprecio.** El producto puede superponerse al precio y al descuento en Desk simple, doble y triple, Mobile horizontal y vertical, Storie, FHD, Mini Tótem y Horizontal 3840 y 5760. El ajuste se refleja en la vista previa y en la descarga.
- **Descuento centrado.** El porcentaje se alinea horizontalmente dentro de la pestaña verde de los portaprecios verticales de Desk simple, Mobile vertical, FHD y Horizontal 3840.
- **Títulos de catálogo.** «Smartphone ZTE» aparece como «Celular ZTE®». «Discos Internos» y «Discos Externos» pasan a «Unidad», con SSD o HDD si el catálogo lo indica y la marca al final, como «Unidad SSD Adata®».
- **Carpeta de salida recordada.** En Edge y Chrome, **Elegir carpeta de salida** aplica a las descargas individuales y por grupo en ambos modos. IndexedDB conserva la selección al reabrir la aplicación. El navegador puede volver a pedir permiso de escritura. Los nombres duplicados reciben un sufijo como `(2)`. **Quitar carpeta** borra la selección y recupera las descargas habituales.

Para usar el filtro de estados con el servidor ya abierto, reinicia `iniciar-mvp.cmd`, recarga con **Ctrl+F5** y vuelve a cargar la semana.
