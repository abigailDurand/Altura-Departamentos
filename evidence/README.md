# Informe inicial de verificación defensiva

**Entorno**. Servidor HTTP en 127.0.0.1 con puerto efímero, SQLite temporal y datos de demostración. El arnés no admite destinos externos. Ejecutar `python3 harness.py` genera una captura nueva por salida estándar. [Registro original](antes.json) con reglas, observaciones, hora UTC, versión de Python y hashes del código.

**Resultado**. Pasaron F01–F05 y S01–S02. Fallaron cuatro requisitos de seguridad y el proceso devolvió 1.

| ID | Observación | Interpretación y criterio de cierre |
|---|---|---|
| S03 | Sin Content-Security-Policy en la portada | Falta una restricción explícita de scripts, formularios, objetos y marcos. Comprobar esas directivas en la respuesta HTML. |
| S04 | Sin X-Content-Type-Options en tres respuestas | Exigir nosniff en HTML, JSON y errores. |
| S05 | Sin Cache-Control en el registro y el error | Exigir no-store. La respuesta de éxito solo contiene un indicador y no devuelve el contacto. |
| S06 | Una solicitud sintética con origen distinto recibió 201. El total pasó de una fila a dos. | La API acepta ese origen. Repetir el caso y comprobar 403 sin una segunda inserción. |

S06 demuestra un comportamiento de la API bajo un cliente de prueba. No acredita que un navegador pueda completar una operación entre sitios. Las cabeceras ausentes son carencias de configuración. Estos resultados no demuestran explotación ni filtración de datos. La evaluación cubre controles predeterminados y no sustituye una prueba de penetración independiente.

## Repetición tras las correcciones

[Antes](antes.json) · [Después](despues.json) · [Primera ejecución de GitHub Actions](https://github.com/abigailDurand/Altura-Departamentos/actions/runs/49628775615)

| Control | Antes | Cambio comprobado | Después |
|---|---|---|---|
| S03 | Sin CSP | Scripts y formularios locales, objetos e incrustación de Altura bloqueados, mapa externo autorizado | Cumple |
| S04 | Sin directiva en 3 respuestas | X-Content-Type-Options con valor nosniff en las 3 | Cumple |
| S05 | Sin directiva en 201 y 404 | Cache-Control con valor no-store en ambas | Cumple |
| S06 | HTTP 201 y 2 filas | Comparación de Origin con el host local y el puerto del servidor | HTTP 403 y 1 fila |

F01 a F05 y S01 a S02 siguen pasando. Total de 7/11 a 11/11. La fila que permanece en S06 corresponde a la solicitud válida previa. El arnés, los criterios, las pruebas de interfaz y los datos de entrada conservan sus huellas. Cambiaron app.py y el estilo de la foto en la ficha para evitar que aparezcan bordes de otra imagen.

La primera ejecución de Chrome completó los dos tamaños de pantalla. El navegador simula la carga de la cartografía externa y comprueba el marcador solicitado. La disponibilidad del proveedor de mapas queda fuera de la prueba.

Para reproducir la comparación, ejecuta el arnés en cada rama y guarda las salidas en archivos nuevos. La marca temporal cambiará. Compara los campos failed, cases y sha256. Las capturas del catálogo quedan como artefactos temporales de la ejecución corregida en Actions.
