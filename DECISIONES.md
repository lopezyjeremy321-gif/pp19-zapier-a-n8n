# Decisiones · PP19

1. **La calculadora puede decir "no migres".** Con facturas bajas y un plan de mantenimiento, n8n autoalojado sale más caro; decirlo genera confianza y evita clientes insatisfechos.
2. **Dos versiones de cada flujo:** laboratorio (ejecutable contra un simulador que registra cada llamada) y producción (nodos reales, credenciales por configurar). Así la lógica se prueba sin cuentas reales.
3. **Aprobación con el nodo Wait de n8n** (reanudación por webhook con `?approved=true`): la persona recibe un enlace; si no aprueba, no sale nada.
4. **Pruebas en dos niveles:** la lógica de cada paso se ejecuta con Node siempre; la prueba de punta a punta necesita Docker. En esta máquina Docker Desktop no arrancó, y se publica como pendiente en lugar de afirmarla.
5. **n8n 3.4.1** (etiqueta `stable` del 26-11-2026), no `latest`: producción no debe actualizarse sola.
6. **Copias con `age`:** el servidor solo tiene la clave pública; robar la copia no basta para leerla.
7. **Caddy** para HTTPS automático y n8n solo en la red interna de Docker.
8. **Tipografía:** Space Grotesk (titulares técnicos), Epilogue (lectura), Geist Mono (cifras de la calculadora); magenta como "conexión" entre pasos.
