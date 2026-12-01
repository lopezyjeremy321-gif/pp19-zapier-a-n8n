# Decisiones · PP19

1. **La calculadora puede decir "no migres".** Con facturas bajas y un plan de mantenimiento, n8n autoalojado sale más caro; decirlo genera confianza y evita clientes insatisfechos.
2. **Dos versiones de cada flujo:** laboratorio (ejecutable contra un simulador que registra cada llamada) y producción (nodos reales, credenciales por configurar). Así la lógica se prueba sin cuentas reales.
3. **Aprobación con el nodo Wait de n8n por POST.** n8n 3.x firma la URL de reanudación (`?signature=...`); añadirle `?approved=true` invalida la firma (401). La decisión viaja en el cuerpo de un POST a la URL firmada sin modificarla. Lo descubrió la prueba real.
4. **Pruebas en dos niveles:** la lógica de cada paso se ejecuta con Node siempre; la prueba de punta a punta corre en n8n real con Docker (12/12).
9. **Postgres 17** (n8n 3.4 marca Postgres 16 como "solo compatibilidad") y `N8N_WEBHOOK_URL` (sustituye a `WEBHOOK_URL`, obsoleta en 3.x).
5. **n8n 3.4.1** (etiqueta `stable` del 26-11-2026), no `latest`: producción no debe actualizarse sola.
6. **Copias con `age`:** el servidor solo tiene la clave pública; robar la copia no basta para leerla.
7. **Caddy** para HTTPS automático y n8n solo en la red interna de Docker.
8. **Tipografía:** Space Grotesk (titulares técnicos), Epilogue (lectura), Geist Mono (cifras de la calculadora); magenta como "conexión" entre pasos.
