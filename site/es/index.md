---
title: "Caso DMARC hasta p=reject para bufetes | Jeiperd"
description: "Caso con datos ficticios: el dominio de un bufete con 9 remitentes pasa de DMARC p=none a p=reject por etapas, con vuelta atrás. Agenda 15 minutos."
url: "https://pp02-dmarc-lab.vercel.app/es/"
lang: "es"
updated: "2026-12-04"
---

# Pasar DMARC de p=none a p=reject sin perder correo legítimo

La mayoría de los dominios publica DMARC y se queda en p=none: cualquiera puede seguir enviando correo haciéndose pasar por ellos. Este laboratorio lee los reportes, encuentra a cada remitente legítimo, lo corrige y solo entonces endurece la política, etapa por etapa.

## Seis etapas, cada una con su regla para avanzar

-

### Observar

14 días de reportes para ver todos los remitentes.
hecho
-

### Corregir

Configurar SPF/DKIM de cada remitente mal configurado.
ahora
-

### Cuarentena 25 %

Avanzar si ≥ 98 % del correo legítimo está alineado 14 días.
pendiente
-

### Cuarentena 100 %

Avanzar si no hay quejas de correo perdido en 14 días.
pendiente
-

### Rechazo 25 %

Avanzar si los rechazos son solo suplantación.
pendiente
-

### Rechazo 100 %

Meta final: el dominio no se puede suplantar.
pendiente

## Lo que muestran los reportes

3,752

mensajes analizados

73%

del correo legítimo alineado

77

mensajes de suplantación

2

remitentes por corregir

## Inventario de remitentes

| Remitente | IP | Mensajes | Alineado | Estado |
| Google Workspace | 192.0.2.10 | 1,827 | 100% | alineado |
| Mailchimp | 192.0.2.31 | 609 | 0% | por corregir |
| QuickBooks | 192.0.2.45 | 399 | 0% | por corregir |
| HubSpot | 192.0.2.52 | 371 | 100% | alineado |
| SendGrid | 192.0.2.77 | 252 | 100% | alineado |
| Stripe | 192.0.2.60 | 140 | 100% | alineado |
| Amazon SES | 192.0.2.88 | 77 | 100% | alineado |
| desconocido 203.0.113.66 | 203.0.113.66 | 49 | 0% | suplantación |
| desconocido 198.51.100.23 | 198.51.100.23 | 28 | 0% | suplantación |

## Cambio DNS exacto de la etapa actual
`_dmarc.ortega-lane.test TXT "v=DMARC1; p=none; rua=mailto:dmarc@ortega-lane.test; fo=1"`

## Plan de vuelta atrás

Si aparece correo legítimo rechazado, volver a la etapa anterior (bajar pct o pasar a quarantine) y revisar el remitente.

## Cómo funciona

- Lee reportes agregados DMARC (RUA) en XML, .gz o .zip con un lector endurecido (sin entidades externas, con límites de tamaño).
- Agrupa remitentes por quién firma o pasa SPF y marca alineado, por corregir o suplantación.
- Arma el plan por etapas con el registro TXT exacto de cada etapa y la condición para avanzar.

[Agenda una llamada de 15 minutos](https://cal.com/viralclip-studio/15min)

## Preguntas frecuentes

### ¿Cuánto tiempo observo los reportes DMARC antes de endurecer la política desde p=none?

El laboratorio empieza con 14 días de reportes para ver cada remitente, y pasa de cuarentena 25 % solo si al menos el 98 % del correo legítimo sigue alineado durante 14 días. Cuarentena 100 % avanza solo tras 14 días sin quejas de correo perdido.

### ¿Qué pasa si se rechaza un correo legítimo después de pasar DMARC a p=reject?

El plan de vuelta atrás retrocede una etapa, bajando el pct o volviendo a cuarentena, y se corrige ese remitente antes de volver a avanzar.

### ¿Qué formatos de reportes DMARC puede leer el laboratorio?

Reportes agregados (RUA) en XML, .gz o .zip, con un parser endurecido que no usa entidades externas y aplica límites de tamaño.

### ¿El laboratorio DMARC detecta remitentes como Mailchimp o QuickBooks que no están alineados?

Sí. Agrupa los remitentes por quién firma o pasa SPF y los marca como alineados, mal configurados o suplantación; en la demo, Mailchimp y QuickBooks estaban al 0 % alineados y eran los dos remitentes a corregir primero.

### ¿El laboratorio me da el registro DNS exacto de cada etapa de DMARC?

Sí. El plan por etapas incluye el registro TXT exacto de cada etapa y la condición para pasar a la siguiente.

### ¿ortega-lane.test es el dominio de un cliente real?

No. Es una demo con datos ficticios, con el dominio ortega-lane.test y rangos de IP de documentación; no es un proyecto de cliente.

### ¿Qué es DMARC explicado en palabras simples?

Es un registro DNS con el que el dueño de un dominio dice a los proveedores de correo qué hacer con los mensajes que dicen venir de su dominio pero no pasan SPF ni DKIM alineados, y a dónde mandar los reportes.

### ¿Qué diferencia hay entre p=none, p=quarantine y p=reject en DMARC?

Con p=none solo se observa y el correo que falla se entrega igual; con p=quarantine se pide tratarlo como sospechoso, normalmente mandarlo a spam; con p=reject se pide rechazarlo.

### ¿Por qué tener DMARC en p=none no protege mi dominio contra la suplantación?

Porque p=none no pide hacer nada con el correo que falla: cualquiera puede seguir enviando correo haciéndose pasar por su dominio. Sirve para observar, no para bloquear.

### ¿Qué significa que un correo esté alineado en DMARC?

Que el dominio del remitente visible (From) coincide con el dominio que firma con DKIM o con el dominio que pasa SPF. Pasar SPF o DKIM con otro dominio no basta para DMARC.

### ¿Qué diferencia hay entre SPF y DKIM?

SPF dice qué servidores pueden enviar correo por un dominio; DKIM añade una firma criptográfica al mensaje que el receptor comprueba con una clave publicada en DNS. DMARC se apoya en los dos.

### ¿Por qué un servicio como Mailchimp puede pasar SPF y aun así fallar DMARC?

Porque a menudo pasa SPF con el dominio propio del proveedor, no con el suyo, y entonces no hay alineación. En la demo, Mailchimp tenía 0 % de correo alineado.

### ¿Qué es un reporte agregado DMARC o RUA?

Es un archivo XML que mandan los proveedores de correo al dominio con el resumen de lo que recibieron: qué IP enviaron, cuántos mensajes y si pasaron SPF, DKIM y DMARC. No incluye el contenido de los correos.

### ¿Cómo empiezo a recibir reportes DMARC de mi dominio?

Publicando en _dmarc.su-dominio un TXT con p=none y una dirección rua=mailto: donde recibirlos. Es exactamente el registro de la etapa observar del plan.

### ¿Para qué sirve pct=25 en un registro DMARC?

Pide aplicar la política solo a una parte del correo que falla. Si algo se rompe, afecta a una fracción y se vuelve atrás bajando un número.

### ¿Qué significan adkim=s y aspf=s en la última etapa de DMARC?

Activan la alineación estricta: el dominio de DKIM o de SPF tiene que coincidir exactamente con el del remitente, sin aceptar subdominios. El plan los añade solo en la etapa final de rechazo al 100 %.

### ¿Cuáles son las seis etapas para pasar de p=none a p=reject?

Observar, corregir, cuarentena al 25 %, cuarentena al 100 %, rechazo al 25 % y rechazo al 100 %. Cada una tiene su registro TXT y una regla para avanzar.

### ¿Cuánto tarda en total llevar un dominio a p=reject?

No hay una fecha fija: cada etapa avanza solo cuando cumple su regla, y varias piden 14 días de datos limpios. Depende sobre todo de cuánto tarde en corregirse cada remitente.

### ¿Cómo se arregla un remitente marcado como por corregir en el inventario?

Configurando SPF o DKIM para que se alinee con su dominio, normalmente activando en ese proveedor la autenticación de dominio para que firme DKIM con su dominio. Es la etapa corregir del plan.

### ¿Cómo distingue el laboratorio una suplantación de un remitente legítimo mal configurado?

Si el proveedor no se reconoce y nada de su correo está alineado, se marca suplantación; si es un proveedor conocido por debajo del 98 % alineado, por corregir; desde el 98 %, alineado.

### ¿Qué servicios de envío de correo reconoce el inventario DMARC?

Google Workspace, Microsoft 365, Zoho Mail, Mailchimp, SendGrid, Amazon SES, HubSpot, QuickBooks, Stripe y Mailgun, identificados por los dominios que firman DKIM o pasan SPF.

### ¿Sirve este plan DMARC si mi correo está en Microsoft 365 en vez de Google Workspace?

Sí, el inventario reconoce Microsoft 365 igual que Google Workspace, y las etapas son las mismas: lo que cambia es cómo se configura DKIM en cada proveedor.

### ¿Qué mostraron los reportes DMARC del dominio demo?

3.752 mensajes analizados, 73 % del correo legítimo alineado, 77 mensajes de suplantación desde dos IP desconocidas y 2 remitentes por corregir. Son datos ficticios.

### ¿Por qué el dominio demo no puede pasar todavía a cuarentena con 73 % alineado?

Porque la regla pide al menos 98 % del correo legítimo alineado durante 14 días. Con 73 %, pasar a cuarentena mandaría a spam correo real de Mailchimp y QuickBooks.

### ¿Por qué el umbral para avanzar es 98 % alineado y no 100 %?

Para dejar margen al correo reenviado, que a veces pierde la alineación aunque el remitente esté bien configurado. Exigir 100 % podría dejar el dominio atascado en p=none.

### ¿Por qué el reenvío de correo puede hacer fallar SPF?

Porque al reenviar, el mensaje sale desde un servidor que no está en su SPF. DKIM suele sobrevivir si el mensaje no se modifica, por eso conviene que cada remitente firme DKIM alineado.

### ¿Es seguro abrir reportes DMARC que llegan de cualquier remitente?

Hay que tratarlos con cuidado, porque un XML con entidades puede leer archivos o tumbar el proceso. El lector del laboratorio usa defusedxml sin DTD ni entidades externas y aplica límites de tamaño.

### ¿Cómo se protege el lector de reportes contra una bomba de compresión?

Limita cada reporte a 20 MB descomprimido y solo acepta zip con un único XML dentro, así un archivo pequeño no puede inflarse hasta llenar la memoria.

### ¿El laboratorio DMARC sube mis reportes a algún servidor?

No. La demo es un sitio estático sin servidor que no procesa datos de nadie en línea; los reportes reales se analizan en local o en el equipo del cliente.

### ¿El laboratorio DMARC es de código abierto y lo puedo ejecutar yo?

Sí, el código es MIT y corre con Python; solo necesita defusedxml. El repositorio incluye los scripts para generar la demo y las pruebas.

### ¿De qué proveedores de correo vienen los reportes de la demo?

Son reportes ficticios con formato de Google, Outlook y Yahoo, en XML, .gz y .zip, para el dominio inventado ortega-lane.test.

### ¿Por qué las IP de la demo empiezan por 192.0.2 o 203.0.113?

Porque son rangos reservados para documentación (RFC 5737), que no pertenecen a nadie. Así la demo no señala la IP de ninguna empresa real.

### ¿Qué pasa con el correo falso que usa mi dominio cuando llego a p=reject?

Los proveedores que aplican DMARC reciben la instrucción de rechazarlo. Esa es la meta de la última etapa: que suplantar el dominio deje de funcionar en esos receptores.

### ¿DMARC evita que me llegue spam a mi propia bandeja?

No. DMARC protege su dominio para que otros no lo usen al escribir a terceros; el spam que usted recibe lo filtra su proveedor de correo.

### ¿Pasar a p=reject asegura que mis correos lleguen a la bandeja de entrada?

No. Tener el correo autenticado y alineado ayuda a que los receptores confíen en él, pero la entrega también depende de la reputación, el contenido y cada proveedor.

### ¿Puede un dominio tener dos registros DMARC?

No debe: tiene que haber un solo registro TXT DMARC en _dmarc. Con dos, los receptores pueden ignorar la política. Por eso el plan cambia el mismo registro en cada etapa.

### No sé qué servicios envían correo con mi dominio, ¿cómo lo averiguo?

Con los reportes agregados de unos 14 días: muestran cada IP y proveedor que envió en nombre de su dominio. El laboratorio los agrupa en un inventario de remitentes.

### ¿Cómo sé cuándo puedo pasar de rechazo al 25 % a rechazo al 100 %?

Cuando los reportes muestran que todo lo rechazado es suplantación y no correo legítimo. Si aparece un remitente real rechazado, se vuelve a la etapa anterior.

### ¿DMARC se aplica también a los subdominios de mi dominio?

Sí, por defecto la política del dominio se hereda en los subdominios, salvo que el registro fije otra con la etiqueta sp. Conviene revisarlo antes de endurecer.

### ¿DMARC necesita que el correo pase SPF y DKIM a la vez?

No. Basta con que uno de los dos pase y esté alineado con el dominio del remitente. Aun así, conviene tener los dos bien configurados.

### ¿El laboratorio lee también los reportes forenses de DMARC?

No, trabaja con los reportes agregados (RUA). Los forenses o de fallo (ruf) traen detalles de mensajes concretos y muchos proveedores no los envían.

### ¿Por qué pasar por cuarentena antes de llegar a rechazo?

Porque en cuarentena el correo que falla suele ir a spam y todavía se puede recuperar; si aparece un remitente legítimo olvidado, el daño es menor que con un rechazo.

### ¿Cómo sé si alguien está suplantando mi dominio para enviar correos?

Los reportes agregados lo muestran como IP desconocidas que envían en su nombre y no pasan nada alineado. En la demo, dos IP desconocidas enviaron 77 mensajes falsos.

### ¿Sirve el plan DMARC por etapas para un despacho de abogados o una empresa pequeña?

Sí, el proceso es el mismo para cualquier dominio. La demo simula un bufete ficticio que envía desde Google Workspace, boletines, facturas y pagos.

### ¿Cuánto cuesta que me ayudes a llevar mi dominio a p=reject?

La página no publica un precio. Puede agendar una llamada de 15 minutos para hablar de su dominio y de sus remitentes.

### ¿Qué se hace en la etapa de observar de DMARC?

Se publica p=none con una dirección rua y se juntan 14 días de reportes para ver todos los remitentes antes de tocar nada.

### ¿Qué pruebas tiene el código del laboratorio DMARC?

20 de 20 pruebas unitarias en verde que cubren el lector, ataques XXE, archivos .gz y .zip, límites de tamaño, el inventario, el plan y el contraste de la página.

### ¿Dónde se publica el registro DMARC en el DNS?

Como registro TXT en el nombre _dmarc delante de su dominio, por ejemplo _dmarc.ortega-lane.test en la demo.

### ¿Qué remitentes del dominio demo ya estaban bien alineados?

Google Workspace, HubSpot, SendGrid, Stripe y Amazon SES estaban al 100 % alineados; solo Mailchimp y QuickBooks quedaban por corregir.

### ¿Qué haría mal si paso directo de p=none a p=reject sin revisar los reportes?

Correo legítimo de servicios sin alinear, como boletines o facturas, podría empezar a rechazarse sin aviso. Por eso el plan va por etapas y con reglas para avanzar.
