# Desarrollo guiado por especificaciones

1. Identifica la regla en specs/criterios.json y su escenario en specs/diseno.md. Antes de ampliar el alcance, actualiza ambos y escribe la prueba.
2. Mantén los datos de demostración separados de los contactos locales. Usa solo datos ficticios en pruebas.
3. Ejecuta python harness.py y revisa cada resultado. El arnés debe fallar si falta una prueba o si se incumple una regla.
4. Conserva la evidencia inicial. Tras cada corrección, repite los mismos casos con una base temporal nueva y compara los resultados. No cambies las expectativas para obtener verde.
5. Prueba el recorrido completo en escritorio y móvil. Nunca publiques la base de contactos ni expongas el servidor local.

## Iteración 2

Los manifiestos de specs/001-aplicacion y specs/002-evaluacion-seguridad vinculan los criterios a requisitos y responsables. La etapa 003 se redacta después de registrar el diagnóstico y antes de editar la implementación. Toda ampliación de alcance comienza en un commit de especificaciones. Conserva los resultados históricos y utiliza una carpeta temporal para repetir pruebas.

El orquestador local ejecuta roles deterministas. Los archivos en agents describen sus límites. No se envían datos a modelos externos. La revisión formal de penetración requiere un informe separado y permanece pendiente.
