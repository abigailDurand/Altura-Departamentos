# Plan de remediación

1. Verificar que los dos IDs pertenecen a la línea base y que su alcance coincide con S07 y S08.
2. En src/app.py, método Handler.end_headers, incorporar las dos políticas de respuesta. Mantener CSP, control de origen y almacenamiento de contactos.
3. Repetir el arnés en una base temporal, comparar las huellas y producir una matriz con el estado de los dos controles. Probar el recorrido visual en CI.
4. Si el mapa o la visita dejan de funcionar, bloquear la integración y revisar el cambio en el servidor. Mantener intactas las evidencias previas.
