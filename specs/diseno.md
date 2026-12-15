# Alcance y decisiones

Una persona busca vivienda en Tingo María. El resultado comercial es una solicitud para coordinar una visita. La reserva formal, los pagos y la transferencia de propiedad quedan fuera del prototipo.

## Recorrido verificable

- F01 y F02. Al abrir el catálogo se muestran los precios en soles. Filtrar por edificio, dormitorios y presupuesto recalcula la selección. La vista de mapa permite elegir un edificio y abrir sus fichas. En cada ficha se identifica la unidad dentro del total de pisos y se puede consultar su punto en OpenStreetMap. Un favorito persiste al recargar el navegador.
- F03 y F04. Una unidad disponible admite nombre y correo. La API verifica la disponibilidad en el catálogo, guarda la solicitud y responde 201. Repetir la solicitud es idempotente. Una unidad reservada se puede consultar sin iniciar una solicitud.
- F05. Los recursos del catálogo residen en el proyecto. La cartografía externa es opcional. Comprobar el recorrido a 390 y 1366 píxeles.
- S01 a S06. Tratar el navegador como cliente no confiable. Separar el catálogo público de las solicitudes privadas. Las verificaciones de seguridad se ejecutan solo contra el proceso local efímero del arnés con contactos ficticios.

## Contratos y ejecución

El archivo catalog.json define edificios con coordenadas WGS84 y sus unidades. Una unidad pertenece a un único edificio. GET /api/catalog entrega ese inventario. POST /api/visits recibe unit, name y email. SQLite conserva los contactos con una restricción única sobre unidad y correo normalizado. La consulta de ventas se hace desde la terminal local.

Primero se fija el contrato de aceptación. Luego se implementan el catálogo y el registro, se captura el resultado inicial y se aplican correcciones en otra rama. El arnés vincula cada ID con una comprobación ejecutable. El navegador complementa las pruebas HTTP con la interacción real.

## Iteración 2

Se conserva el comportamiento funcional de la primera entrega. El mapa muestra edificios sin pedir la ubicación del comprador. La portada debe denegar los permisos de cámara, micrófono y geolocalización del visitante (S07) y aislar ventanas de otros orígenes (S08). Se verifican las declaraciones HTTP dentro del mismo proceso local. No se infiere explotación a partir de una cabecera ausente.
