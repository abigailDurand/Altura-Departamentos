# Resultado del arnés

13 de 13 criterios conformes.
Prueba de penetración formal pendiente.

| Caso | Criterio | Resultado |
|---|---|---|
| F01 | Cada departamento tiene un identificador único, edificio, número, piso válido, área, dormitorios, baños y precio positivo en PEN. | Cumple |
| F02 | Cada edificio tiene dirección y coordenadas geográficas válidas y reúne varias unidades. | Cumple |
| F03 | Una solicitud válida se guarda una sola vez por unidad y correo. La confirmación no devuelve datos de contacto. | Cumple |
| F04 | La API rechaza contactos inválidos, unidades inexistentes y unidades reservadas sin guardar la solicitud. | Cumple |
| F05 | La portada, scripts, estilos e imágenes locales están disponibles y los tipos de contenido son correctos. | Cumple |
| S01 | El catálogo no expone contactos ni ofrece una ruta pública de lectura de solicitudes. | Cumple |
| S02 | El registro exige JSON de tamaño acotado y valida su estructura. | Cumple |
| S03 | La política de contenido limita el origen de scripts, formularios y objetos y evita la incrustación por terceros. | Cumple |
| S04 | El navegador debe respetar el tipo MIME declarado incluso en respuestas de error. | Cumple |
| S05 | Las respuestas del registro de visitas deben prohibir el almacenamiento en caché. | Cumple |
| S06 | El servidor debe rechazar solicitudes de visita con origen web distinto al de la aplicación. | Cumple |
| S07 | La portada declara deshabilitados cámara, micrófono y ubicación del visitante. | Cumple |
| S08 | La portada declara aislamiento de ventanas de otros orígenes. | Cumple |
