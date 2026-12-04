---
title: "Migrar de Zapier a n8n para negocios | Jeiperd"
description: "Caso demo: calculadora de ahorro, inventario de Zaps, servidor endurecido y aprobación humana antes de llegar al cliente. $500–2,000. Calcula tu ahorro."
url: "https://pp19-zapier-a-n8n.vercel.app/es/"
lang: "es"
updated: "2026-12-04"
---

# Migración de Zapier a n8n autoalojado en un servidor endurecido

Caso demo: paso tus Zaps a n8n autoalojado con un servidor endurecido, copias cifradas y aprobación humana antes de que algo salga a tus clientes. Y te digo con números cuándo no te conviene.

Calcula tu ahorro[Agenda 15 minutos](https://cal.com/viralclip-studio/15min)

## ¿Te conviene?

###

## Inventario demo: 12 Zaps, 1,968 tareas al mes

Ferretería ficticia. Zapier cuenta cada acción como tarea (los filtros y disparadores no); n8n autoalojado no tiene límite de tareas.

| Zap | Qué hace | Tareas/mes | Nodos en n8n | Equivalencia |
| Z01 | Formulario web → contacto en CRM | 360 | Typeform Trigger → Set / Code → HubSpot | directo |
| Z02 | Pedido de la tienda → hoja de ventas | 620 | Shopify Trigger → Google Sheets | directo |
| Z03 | Factura pagada → aviso en Slack | 240 | Webhook (QuickBooks webhooks) → Slack | vía webhook/HTTP |
| Z04 | Cliente nuevo → correo de bienvenida | 150 | Shopify Trigger → Wait (aprobación humana por enlace) → Gmail | directo aprobación |
| Z05 | Inventario bajo → alerta interna | 60 | Schedule Trigger → Google Sheets → IF → Slack | directo |
| Z06 | Resumen diario de ventas → correo al dueño | 90 | Schedule Trigger → Google Sheets → Set / Code → Gmail | directo |
| Z07 | Stock bajo mínimo → orden de compra al proveedor | 45 | Google Sheets Trigger → IF → Wait (aprobación humana por enlace) → Gmail | directo aprobación |
| Z08 | Entrega agendada → SMS al cliente | 210 | Google Calendar Trigger → Wait (aprobación humana por enlace) → Twilio | directo aprobación |
| Z09 | Reseña nueva en Google → aviso en Slack | 25 | Schedule + HTTP Request (API de Business Profile) → Slack | sin nodo: API |
| Z10 | Reembolso → hoja + Slack | 36 | Shopify Trigger → Google Sheets → Slack | directo |
| Z11 | Factura de proveedor por correo → Drive + hoja | 120 | Gmail Trigger → Google Drive → Google Sheets | directo |
| Z12 | Copia semanal de las hojas → Drive | 12 | Schedule Trigger → Google Sheets → Set / Code → Google Drive | directo |

## Servidor endurecido, no solo «n8n instalado»

- Usuario sin root con sudo; acceso solo con llave SSH
- SSH sin root ni contraseñas
- Firewall: solo 22, 80 y 443
- fail2ban contra fuerza bruta en SSH
- Actualizaciones de seguridad automáticas
- HTTPS automático con Caddy; n8n nunca expuesto directo
- n8n y Postgres en versiones fijas; actualizar tras probar
- Copias diarias cifradas (age) fuera del servidor, 30 días
- Prueba de restauración mensual en una base desechable
- Aprobación humana antes de enviar a clientes o proveedores
- Flujo de alertas: cualquier error avisa al responsable
- Secretos en .env del servidor, nunca en el repositorio

## Medido

-

13/13

flujos con estructura y lógica verificadas (Node)

-

12/12

flujos probados de punta a punta en n8n real

-

8/8

scripts del servidor: sintaxis y simulación

-

0

violaciones de accesibilidad (axe)

La lógica de cada flujo se ejecuta en pruebas automáticas; la prueba de punta a punta en n8n real (webhook → aprobación → envío, rechazo y alerta de error) corre con Docker. Resultados: verificacion/ en el repositorio.

## Cómo se hace el cambio

- Inventario y presupuesto a partir de tu historial de tareas de Zapier.
- Servidor endurecido e n8n instalado; flujos reconstruidos y probados con datos de ejemplo.
- Una semana en paralelo: ambos corren, n8n solo en modo borrador/aprobación.
- Cambio Zap por Zap; Zapier queda en pausa, no borrado, 30 días (volver atrás = encenderlo).

## Licencia

n8n usa la Sustainable Use License: se puede usar para fines internos de un negocio, pero no revender como servicio alojado. Por eso cada cliente tiene su propia instancia en su servidor y su cuenta; yo la instalo y la mantengo como contratista. [Texto de la licencia](https://docs.n8n.io/sustainable-use-license/)

## Precio

-

### Migración

$500–2,000

Según el número de Zaps; incluye 30 días de correcciones.

-

### Mantenimiento opcional

desde $49/mes

Actualizaciones, revisión de copias y monitoreo. Sin «soporte de por vida»: n8n cambia varias veces al año.

## Preguntas frecuentes

### ¿Cuánto cuesta migrar de Zapier a n8n autoalojado?

La migración cuesta de $500 a $2,000, pago único según el número de Zaps, e incluye 30 días de correcciones. El mantenimiento opcional cuesta desde $49 al mes.

### ¿Cuánto cuesta al mes un servidor para n8n autoalojado?

Un VPS de 2 vCPU / 4 GB suele costar de $6 a $12 al mes. La calculadora de la página lo compara con tu factura de Zapier.

### ¿Puedo volver a Zapier si algo falla después de pasar a n8n?

Sí. Se cambia Zap por Zap después de una semana en paralelo, y Zapier queda en pausa, no borrado, 30 días, así que volver atrás es encenderlo otra vez.

### ¿n8n autoalojado tiene límite de tareas como Zapier?

No, n8n autoalojado no tiene límite de tareas. Zapier cuenta cada acción como tarea; los filtros y disparadores no cuentan.

### ¿Un contratista puede alojar n8n para mi negocio con la Sustainable Use License?

La licencia permite usarlo para fines internos de un negocio, pero no revenderlo como servicio alojado. Por eso cada cliente tiene su propia instancia en su servidor y su cuenta, instalada y mantenida por un contratista.

### ¿Qué seguridad trae el servidor de n8n, además de instalar n8n?

SSH solo con llave y sin root, firewall abierto solo en 22, 80 y 443, fail2ban, actualizaciones de seguridad automáticas y HTTPS con Caddy. Las copias son diarias, cifradas y fuera del servidor durante 30 días, con prueba de restauración mensual.

### ¿Cuándo no conviene migrar de Zapier a n8n?

Con una factura baja de Zapier y un plan de mantenimiento, n8n autoalojado puede salir más caro. La calculadora lo dice tal cual: con la factura demo de $103,50, el primer año con mantenimiento de $49 salía $242 más caro que Zapier.

### ¿En cuántos meses se paga sola una migración a n8n?

Depende de tu factura. En la demo, una migración de $800 sin mantenimiento se recuperaba en 8,4 meses con una factura de $103,50; con una factura de $400 al mes se recupera en unos 5 meses.

### ¿Cómo funciona la calculadora de ahorro entre Zapier y n8n?

Escribes tu factura mensual de Zapier, el costo del servidor, el plan de mantenimiento (ninguno, $49 o $99) y el precio único de la migración, y te dice si el cambio se paga y cuándo.

### ¿Qué cuenta como tarea en la factura de Zapier?

Zapier cuenta como tarea cada paso de acción que se ejecuta; los disparadores y los filtros no cuentan. El inventario suma tus tareas al mes a partir del historial.

### ¿Qué necesitas de mí para cotizar una migración de Zapier?

Tu factura de Zapier y acceso de lectura al historial de tareas, para que el inventario cuente las tareas al mes y traduzca cada Zap a nodos de n8n. La cotización sale de ese inventario.

### ¿Qué accesos necesitas para hacer la migración?

Autorización por escrito y acceso al historial de tareas de Zapier, a las cuentas de las apps conectadas, a la cuenta del proveedor del VPS a tu nombre y a tu dominio.

### ¿De quién son el servidor de n8n y los flujos después de la migración?

Tuyos. El servidor, el dominio, las cuentas de las apps y la instancia de n8n están a tu nombre, y las claves (.env, clave de cifrado y clave privada de copias) se te entregan.

### ¿Todos los Zaps se pueden reconstruir en n8n con un nodo nativo?

La mayoría sí. En la demo, 10 de 12 Zaps tenían nodo directo (3 con paso de aprobación añadido), el aviso de factura pagada usó webhooks de QuickBooks y la alerta de reseñas de Google necesitó una llamada HTTP a la API de Business Profile porque no hay nodo.

### ¿Qué apps había en el inventario demo de Zaps?

Typeform, HubSpot, Shopify, Google Sheets, webhooks de QuickBooks, Slack, Gmail, Google Calendar, Twilio, Google Drive y la API de Google Business Profile, en 12 Zaps de una ferretería ficticia.

### ¿Qué es el paso de aprobación humana antes de que n8n envíe correos o SMS a clientes?

Los flujos que envían a clientes o proveedores se detienen en un nodo Wait hasta que una persona aprueba por enlace; rechazar bloquea el envío. En la demo cubre el correo de bienvenida, las órdenes de compra y el SMS de entrega.

### ¿Puedo quitar la aprobación humana en un flujo que envía a clientes?

Sí, pero solo si lo pides por escrito para ese flujo concreto. Por defecto, todo flujo que envía mensajes a terceros requiere la aprobación de una persona.

### ¿Cómo me entero si un flujo de n8n falla?

Un flujo de alertas con Error Trigger queda como flujo de error de todos, así que cualquier fallo avisa al dueño. La prueba de punta a punta comprueba que un error dispara la alerta.

### ¿Cómo se probaron los flujos migrados a n8n?

La lógica de cada paso se ejecuta con datos de ejemplo en pruebas automáticas (13 de 13), y una prueba de punta a punta en n8n real con Postgres cubrió webhook, aprobación, envío, rechazo y alerta de error (12 de 12).

### ¿Cuánto tarda una migración de Zapier a n8n desde el inicio hasta el corte?

El runbook prevé el inventario el día 1, el servidor el día 2, los flujos de los días 3 a 6 y después una semana en paralelo, con cambio Zap por Zap. Los 30 días de correcciones cuentan desde el corte.

### ¿Qué pasa durante la semana en que Zapier y n8n corren en paralelo?

Ambos sistemas corren 7 días; en n8n, los flujos que envían a terceros quedan en modo aprobación, y cada día se comparan los resultados con Zapier antes de cambiar cada Zap.

### ¿Cuándo debo cancelar mi suscripción de Zapier después de pasar a n8n?

Cuando todo haya funcionado 30 días después del corte. Hasta entonces Zapier queda en pausa, no borrado, para poder volver atrás.

### ¿Qué recibo al terminar la migración?

Los accesos al servidor y a las apps, el .env guardado en tu gestor de contraseñas, el runbook de la migración y el informe de pruebas.

### ¿Cómo se divide el pago de la migración?

Según la plantilla de contrato, 50 % al inicio y 50 % al corte. El mantenimiento posterior es opcional y mes a mes.

### ¿Qué incluye el plan opcional de mantenimiento de n8n?

Actualizaciones, revisión de copias y monitoreo, desde $49 al mes. No hay soporte de por vida porque n8n cambia varias veces al año.

### ¿Qué pasa si no contrato mantenimiento y sale una actualización mayor de n8n?

Las actualizaciones mayores fuera del plan de mantenimiento se cotizan aparte. Las versiones están fijadas, así que el servidor no se actualiza solo sin probar.

### ¿Por qué fijar la versión de n8n en vez de usar la etiqueta latest?

Producción no debe actualizarse sola. Las versiones de n8n y Postgres están fijadas y se actualizan después de probar; la demo usa n8n 3.4.1 con Postgres 17.

### ¿Qué tamaño de VPS basta para n8n autoalojado en un negocio pequeño?

La página toma como referencia un VPS de 2 vCPU / 4 GB, que suele costar de $6 a $12 al mes. El servidor va en tu propia cuenta del proveedor.

### ¿Qué sistema operativo y componentes usa el servidor de n8n?

Ubuntu 24.04 en el VPS, con Docker Compose corriendo n8n, Postgres y Caddy. A n8n solo se llega a través de Caddy, nunca queda expuesto directo.

### ¿Cómo se cifran las copias de n8n y quién tiene la clave?

Las copias se cifran con age. El servidor solo tiene la clave pública y la privada queda fuera del servidor, contigo, así que robar una copia no basta para leerla.

### ¿Dónde se guardan las copias de n8n?

Fuera del servidor, en un almacenamiento a tu nombre con otro proveedor, sincronizado con rclone. Se guardan 30 días.

### ¿Cómo sabes que las copias de n8n de verdad se restauran?

Una vez al mes se restaura la última copia en una base de datos desechable y se cuentan los flujos restaurados.

### ¿Qué pasa si pierdo la clave de cifrado de n8n?

Sin la N8N_ENCRYPTION_KEY no se pueden leer las credenciales guardadas en n8n. Por eso se guarda en tu gestor de contraseñas.

### ¿Dónde se guardan las claves de API y contraseñas en el servidor de n8n?

Los secretos van en el .env del servidor y en las credenciales de n8n, nunca en archivos del repositorio.

### ¿Por qué SSH solo con llave y sin acceso de root en el servidor?

Las contraseñas se pueden adivinar por fuerza bruta y el acceso directo de root da control total a un atacante. Se entra con un usuario sudo sin privilegios de root y llave SSH, y fail2ban bloquea los intentos repetidos.

### ¿Para qué necesita el servidor Caddy delante de n8n?

Caddy activa y renueva HTTPS por sí solo y mantiene n8n en la red interna de Docker, así que n8n nunca queda expuesto directo a internet.

### ¿Cómo se comprueba el endurecimiento del servidor antes de ponerlo en marcha?

Un script de auditoría revisa la instalación, y el script de endurecimiento puede probarse antes en modo simulación. Los 8 scripts del servidor pasaron revisión de sintaxis y simulación.

### ¿Puedo revender a mis clientes automatizaciones hechas con n8n?

Eso queda fuera del uso interno del negocio de la Sustainable Use License, así que antes de empezar se revisa con n8n la licencia comercial que corresponda. No es asesoría legal.

### ¿Alojarás mi n8n en un servidor compartido con otros clientes?

No. Cada cliente tiene su propia instancia en su servidor y su cuenta; un servidor compartido para varios clientes sería ofrecer n8n como servicio alojado.

### ¿n8n es de código abierto?

n8n tiene el código disponible bajo la Sustainable Use License, que no es una licencia de código abierto clásica. El código de este repositorio es MIT; n8n mantiene su propia licencia.

### ¿Cuál es el límite de responsabilidad del contrato de migración?

En la plantilla de contrato, la responsabilidad total se limita a lo pagado por el cliente en los 3 meses anteriores al reclamo, sin daños indirectos. Es una plantilla, no asesoría legal.

### ¿Qué pasa si el propio servidor de n8n se cae después del cambio?

Se restaura la última copia con el procedimiento de prueba de restauración, o se vuelve a Zapier, que sigue intacto 30 días.

### ¿Ferretería Los Alcarrizos es un cliente real?

No. Es una ferretería ficticia; su factura de Zapier de $103,50 y sus volúmenes de tareas son inventados para el ejemplo.

### ¿Cuántas tareas al mes tenía el inventario demo?

1.968 tareas al mes en 12 Zaps; el más grande era el de pedido de la tienda a hoja de ventas, con 620.

### ¿n8n permite un flujo de pedido de Shopify a Google Sheets como en Zapier?

Sí. En el inventario demo, el Zap de pedido de Shopify a hoja de ventas pasa directo a un Shopify Trigger y un nodo de Google Sheets.

### ¿n8n puede ejecutar tareas programadas como un correo diario con el resumen de ventas?

Sí. La demo usa un Schedule Trigger para el resumen diario de ventas, la alerta de inventario bajo y la copia semanal de las hojas a Drive.

### ¿Puedo probar yo mismo el código de la migración?

Sí. El repositorio es público con licencia MIT, con el inventario, el generador de flujos, los scripts del servidor y las pruebas; la prueba de punta a punta en n8n real necesita Docker.

### ¿La página de la migración de Zapier a n8n es accesible?

Sí. axe encontró 0 problemas de accesibilidad en inglés y español, en modo claro y oscuro.

### ¿Cómo agendo una llamada para dejar Zapier?

Usa el botón de reservar 15 minutos en la página, o escribe a jeremy@jeiperdservices.com o por WhatsApp.

### ¿Ofreces la migración en español?

Sí. La página y la documentación del repositorio están en inglés y español, y Jeremy López trabaja desde República Dominicana.
