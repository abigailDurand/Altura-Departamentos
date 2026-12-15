# Altura · Tingo María

Aplicación web local para explorar departamentos en venta y guardar solicitudes de visita. Tres edificios y seis unidades ficticias. Las imágenes generadas con IA son ilustrativas. No se confirman citas, cobran pagos ni envían correos.

## Ejecución

Con Python 3.11 o posterior, desde la carpeta raíz, ejecuta `python3 app.py` y abre [Altura](http://127.0.0.1:8000). En Windows puedes sustituir `python3` por `py`. No requiere instalar dependencias para la aplicación ni el arnés HTTP.

1. Filtra por edificio, dormitorios y presupuesto. Guarda una unidad con el corazón. La selección permanece en el navegador.
2. En Mapa, elige un edificio. El marcador y la cartografía de OpenStreetMap requieren internet. Las coordenadas y la dirección siguen visibles sin conexión.
3. Abre la ficha de Bosque Alto 502. Verifica el piso 5 de 8, sus características y el precio. Solicita una visita con datos ficticios.
4. Ejecuta `python3 app.py visitas` en otra terminal para revisar las solicitudes locales. El archivo visitas.sqlite se excluye de Git. Cierra el servidor con Ctrl+C.

## Pruebas

- [Especificaciones](specs/diseno.md) y [criterios ejecutables](specs/criterios.json). El arnés crea y destruye una base de prueba independiente en cada ejecución.
- `python3 harness.py` imprime JSON con huellas SHA-256, resultados y observaciones. Devuelve 1 si una regla falla. La versión corregida pasa las 11 reglas. Consulta [evidencia inicial](evidence/antes.json) y [verificación posterior](evidence/despues.json) e [informe comparativo](evidence/README.md).
- Para la prueba adicional de interfaz se necesita Google Chrome instalado. En un entorno virtual ejecuta `python3 -m pip install playwright==1.55.0` y luego `python3 check_ui.py`. Simula únicamente la respuesta del mapa externo, verifica el marcador en la URL y toma capturas temporales a 1366 y 390 píxeles.

Uso académico local. Mantén esta versión fuera de producción y emplea solo contactos ficticios.

## Versión corregida

La rama fix/mitigaciones acumula el catálogo del primer PR y las correcciones del segundo. Las verificaciones funcionales usan el origen local de la página. Abre la dirección indicada por el servidor para enviar formularios. Los dos PR están encadenados para que el segundo muestre solo las diferencias.

La comprobación de origen no autentica usuarios. Antes de emplear datos reales, el prototipo requeriría un servidor de producción, HTTPS, controles de acceso del equipo comercial, protección frente al abuso y reglas de retención de contactos.
