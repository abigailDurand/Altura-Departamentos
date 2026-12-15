# Altura · Tingo María

Aplicación web local para explorar departamentos en venta y guardar solicitudes de visita. Tres edificios y seis unidades ficticias. Las imágenes generadas con IA son ilustrativas. No se confirman citas, cobran pagos ni envían correos.

## Ejecución

Con Python 3.11 o posterior, desde la carpeta raíz, ejecuta `python3 app.py` y abre [Altura](http://127.0.0.1:8000). En Windows puedes sustituir `python3` por `py`. No requiere instalar dependencias para la aplicación ni el arnés HTTP.

1. Filtra por edificio, dormitorios y presupuesto. Guarda una unidad con el corazón. La selección permanece en el navegador.
2. En Mapa, elige un edificio. El marcador y la cartografía de OpenStreetMap requieren internet. Las coordenadas y la dirección siguen visibles sin conexión.
3. Abre la ficha de Bosque Alto 502. Verifica el piso 5 de 8, sus características y el precio. Solicita una visita con datos ficticios.
4. Ejecuta `python3 app.py visitas` en otra terminal para revisar las solicitudes locales. El archivo visitas.sqlite se excluye de Git. Cierra el servidor con Ctrl+C.

## Segunda iteración guiada por especificaciones

El producto ya existía en main. Esta iteración mantiene los 11 controles anteriores y añade 2 requisitos de configuración. [Resultados históricos de la primera entrega](evidence/README.md).

| Etapa | Especificación | Implementación | Evidencia |
|---|---|---|---|
| 001 | [Aplicación](specs/001-aplicacion/spec.md) | [Casos funcionales](tests/functional/catalog.py) | F01–F05 |
| 002 | [Evaluación defensiva](specs/002-evaluacion-seguridad/spec.md) | [Contratos HTTP](tests/security/contracts.py) | [Informe inicial](evidence/before/report.md) y [hallazgos](evidence/before/findings.json) |

Los manifiestos acceptance.json asignan requisitos y definen los valores de los dos nuevos controles. [criterios.json](specs/criterios.json) mantiene el texto común. Cada carpeta de especificación incluye plan y tareas. Se comprueba la cobertura de todos los identificadores.

El [orquestador](harness/orchestrator.py) usa funciones Python para los cuatro [roles](agents). El desarrollador y el revisor de seguridad ejecutan sus casos. El rol de remediación comprueba la correspondencia entre hallazgos y parches. El verificador compara los resultados. La escritura de código y la aprobación del parche requieren intervención del responsable del cambio. No hay agentes de IA autónomos ni servicios de pago.

## Reproducir

- Ejecuta `python3 harness.py` para obtener los resultados en JSON. Usa `python3 harness.py --out run-evidence` para guardar informe, hallazgos, estado y resultados en una carpeta nueva. Cada ejecución crea su propia base temporal. El arnés rechaza sobrescribir directorios.
- Ejecuta `python3 -m unittest discover -v` para probar el verificador. Los casos de regresión cubren duplicados, cambios de prueba y cierres inconsistentes.
- Para el recorrido opcional, instala Google Chrome y en un entorno virtual ejecuta `python3 -m pip install playwright==1.55.0` y `python3 check_ui.py`. La prueba simula la respuesta del mapa externo y verifica el marcador solicitado.
- En el diagnóstico inicial pasan 11 de 13. El proceso devuelve 1 por S07 y S08. Es la señal de que falta aplicar las políticas explícitas. CI conserva las capturas y reportes durante siete días.

La prueba de penetración formal queda pendiente. Consulta el [alcance](specs/002-evaluacion-seguridad/scope.md). Esta demo es local y solo utiliza datos ficticios.

## 003 · Corrección y verificación

La [especificación de mitigaciones](specs/003-mitigaciones/spec.md) relaciona los dos hallazgos iniciales con las políticas de la portada. El cambio de servidor está en [Handler.end_headers](src/app.py). El mapa usa coordenadas de los edificios y no requiere localizar al visitante.

En la rama corregida pasan 13 de 13 controles. Revisa la [matriz comparativa](evidence/after/comparison.md), el [informe posterior](evidence/after/report.md) y las [observaciones y huellas](evidence/after/results.json). Para repetir el diagnóstico original usa la rama spec/segunda-evaluacion. Para repetir el cierre usa fix/politicas-altura. Conserva los directorios de evidencia y ejecuta el arnés en cada rama sin editar las pruebas.
