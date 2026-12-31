# Juegos en familia

> Juegos para la tele, hechos en casa, que se manejan con la tableta, el móvil o el mando de la tele.
> Sin cuentas y sin anuncios. Las fotos, los nombres y los marcadores se quedan en la tele.

[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-6E5BE8?style=flat-square)](LICENSE)
![Android TV 9 y 12](https://img.shields.io/badge/Android_TV-9_y_12-3ECF8E?style=flat-square)

*[English version](README-EN.md)*

**[Mira cómo se juega en kchda.pacocacheda.com](https://kchda.pacocacheda.com/)**

En la Navidad de 2025 jugamos en casa a un juego de dibujar que venía con una suscripción. Al año siguiente ya no la
teníamos, así que hice los nuestros.

## Qué hay

| App | Qué es |
|---|---|
| **Garabatos** | Dibujar y adivinar. Palabras por familias y en tres niveles. Los niños juegan con imagen y más tiempo, y los más pequeños pintan sin puntos. |
| **Borrones** | Una imagen aparece poco a poco y gana quien antes grita qué es. Cada casa pone sus imágenes. |
| **Fotomatón** | Fotos con el móvil que salen en la tele con marco. Hay una ruleta de retos. Sin puntos. |
| **¿Qué suena?** | Suena un trocito de canción y gana quien antes la adivina. Sin móviles: hay un solo pulsador en el centro, el mando de la tele o un iPad, y se contesta hablándole. |
| **¿Quién sabe más?** | Preguntas en la tele, que las lee en voz alta, y todos contestan a la vez con botones de colores en el móvil. Cuanto antes, más puntos. |
| **Juegos en familia** | La pantalla de la tele que los reúne. Si se instala otro juego, aparece solo. |

## Cómo se juega

Cada animación muestra la tele y el mando uno junto al otro. Los nombres, los dibujos y la «foto» son inventados, y las carátulas de los discos están tapadas.

**Juegos en familia**: el menú de la tele; se elige con el mando y se abre con OK. *(Recreado a partir del código: es una pantalla nativa de Android que no se puede grabar desde fuera.)*

![El menú Juegos en familia](docs/menu.gif)

**Garabatos**: uno dibuja en el iPad, la tele lo enseña a la vez y los demás adivinan.

![Una partida de Garabatos](docs/garabatos.gif)

**Borrones**: la imagen aparece poco a poco; cuanto antes se acierta, más puntos.

![Una partida de Borrones](docs/borrones.gif)

**Fotomatón**: foto con el móvil, sale con marco en la tele, y una ruleta de retos.

![El Fotomatón](docs/fotomaton.gif)

**¿Qué suena?**: los nombres se apuntan en el iPad y el mando se deja en el centro. La canción suena a trocitos (1, 3, 7 y 30 segundos); quien la sabe coge el mando, pulsa OK y la dice. Si acierta, elige su nombre en la tele con las flechas, y con otro OK pasa a la siguiente.

![Una partida de ¿Qué suena?](docs/que_suena.gif)

**¿Quién sabe más?**: la tele lee la pregunta y todos contestan a la vez desde el móvil; al final, podio.

![Una partida de ¿Quién sabe más?](docs/quien_sabe.gif)

## Cómo funciona

```mermaid
flowchart LR
    M[Móvil o tableta] -->|escanea el QR| S[Servidor dentro<br/>de la app de la tele]
    S -->|página con el mando| M
    S --> T[Pantalla de la tele]
    S --> D[(Fotos, nombres y palabras<br/>guardados en la tele)]
```

La app de la tele lleva dentro un servidor web pequeño, escrito sin librerías. En el móvil no se instala nada: se escanea
un código y se abre una página.

## Qué sale de casa

Casi todo se queda en la red de casa: fotos, nombres, puntos, dibujos y preguntas propias se guardan en la tele. Salen tres cosas:

- **¿Qué suena?** pide a Apple las canciones de la partida (trozos de 30 segundos y carátulas). Apple ve qué canciones se piden y
  desde qué conexión.
- **La voz.** Lo que se dice al mando de la tele lo transcribe el reconocimiento de voz de Google que trae la tele, y lo que se
  dice al iPad, el de Apple. Se rigen por las condiciones de cada uno.
- **La lectura en voz alta** de ¿Quién sabe más? usa la voz de la tele (Google), que puede funcionar sin conexión.

## Decisiones de diseño

- **Primero la mecánica, luego la pantalla, luego el código.** Cada juego se acordó por escrito y en un guion de pantallas
  antes de programarlo.
- **Se mira la tele, no el móvil.** En Garabatos y Borrones hay un solo mando que se pasa. En ¿Qué suena? hay un solo pulsador en
  el centro (el mando de la tele o el iPad): antes de cada canción la tele pide dejarlo ahí, y gana quien lo coge primero y acierta.
  En ¿Quién sabe más? cada uno tiene su móvil, pero solo para pulsar: la pregunta y los marcadores están en la tele.
- **Todas las pantallas de inicio se parecen.** «¿Quién juega?» con la lista de jugadores, los ajustes en tarjetas y abajo
  «Partida de unos N minutos» y «¡A jugar!», igual en Garabatos, Borrones, ¿Qué suena? y ¿Quién sabe más?.
- **La tele no sabe la palabra.** En Garabatos no la recibe mientras está en juego, así que no puede enseñarla por error.
- **Una wifi para los invitados.** En ¿Quién sabe más?, quien maneja la partida puede apuntar desde su móvil una wifi de invitados, y la sala
  enseña dos códigos: uno para entrar en esa wifi y otro para entrar en el juego. La clave se queda en la tele: los móviles
  solo ven el nombre. Debajo de los códigos no sale la dirección de la tele, solo qué hacer.
- **Que se corte la wifi no estropea la noche.** La partida sigue donde estaba y las fotos esperan en el móvil.
- **La wifi no quita puntos.** En ¿Quién sabe más? los botones del móvil están encendidos desde que sale la pregunta, así que no
  hay que esperar a que la tele avise. Se puede contestar mientras la tele lee (cuenta como el segundo 0), y la tele mide el
  tiempo desde que acaba de leer hasta que le llega cada respuesta.
- **El micrófono que hay.** Los navegadores solo dan el micrófono a páginas seguras (https), y un móvil cualquiera no se fía de la
  tele. Por eso ¿Qué suena? escucha con el mando de la tele (que solo abre su micro al pulsar un botón: de ahí el OK) o con un iPad
  al que se le instala un certificado propio una vez. En el iPad se pulsa «¡La sé!» y luego «Pulsa y habla». El dictado de Safari
  a veces no transcribe nada; entonces se dice en voz alta y se marca en el iPad qué se ha acertado. Con el mando va mejor.
- **Medir en el aparato real.** Entre el trazo y la respuesta de la tele pasan 47 ms de mediana en un Mi Box 3 y 33 ms en
  una Sony con Android 12. Son lecturas puntuales, no una prueba de rendimiento.

## Límites

- Solo se ha probado en un Xiaomi Mi Box 3 (Android 9) y una Sony BRAVIA (Android 12). El Fotomatón, ¿Qué suena? y ¿Quién sabe más?, solo en la Sony.
- Las páginas van por la red local sin cifrar, así que hay que usarlo en una wifi de confianza. Quien esté en ella puede ver
  y borrar las fotos del Fotomatón.
- Borrones no trae imágenes. `herramientas/muestra.py` crea tres familias con ilustraciones libres.
- Los marcos de Fin de año llevan escrito 2027. Se cambian en `herramientas/marcos.py`.
- ¿Qué suena? usa los trozos de 30 segundos y las carátulas del catálogo público de Apple (sin cuenta). La tele los descarga la
  primera vez y los guarda, así que esa primera partida necesita internet. Las listas están en `herramientas/canciones/`.
  Las condiciones de Apple limitan ese contenido a promocionar su tienda, no a entretener; por eso el juego muestra el distintivo
  oficial de Apple Music en la tele. Quien lo instale lo usa bajo su responsabilidad.
- Las preguntas de «Repaso del 2026» de ¿Quién sabe más? caducan: hay que rehacerlas cada año en `herramientas/preguntas/`.
- El certificado del iPad lo crea `herramientas/certificado.sh` en `privado/`, que no se sube.

## Probarlo en un ordenador

Hace falta Java.

```bash
mkdir -p out/pc out/pcf out/fotos privado
javac -d out/pc app/src/com/pacocacheda/juego/Servidor.java pruebas/Local.java
java -cp out/pc Local garabatos     # o borrones

javac -d out/pcf fotomaton/src/com/pacocacheda/fotomaton/Servidor.java pruebas/LocalFotos.java
java -cp out/pcf LocalFotos out/fotos

javac -d out/pcm musica/src/com/pacocacheda/musica/Servidor.java pruebas/LocalMusica.java
java -cp out/pcm LocalMusica out/musica-cache

javac -d out/pct trivial/src/com/pacocacheda/trivial/Servidor.java pruebas/LocalTrivial.java
java -cp out/pct LocalTrivial out/trivial-datos
```

| | Tele | Mando |
|---|---|---|
| Garabatos y Borrones | `http://localhost:8080/tele` | `http://localhost:8080/` |
| Fotomatón | `http://localhost:8081/tele` | `http://localhost:8081/` |
| ¿Qué suena? | `http://localhost:8082/tele` | `http://localhost:8082/ipad` |
| ¿Quién sabe más? | `http://localhost:8083/tele` | `http://localhost:8083/` |

## Compilar las apps

```bash
BT=<build-tools 34> PL=<platform-28/android.jar> R8=<r8.jar> bash compilar.sh
```

La primera vez crea una clave de firma en `privado/`, que no se sube. Guárdala: sin ella no se pueden actualizar las apps ya
instaladas. Los juegos solo se ven entre sí si van firmados con la misma clave.

## Carpetas

- `app/`: el motor de Garabatos y Borrones. Las reglas están en `juego.js` y `borrones.js`, sin nada de pantalla.
- `juegos/`: lo propio de cada app (nombre, portada e iconos).
- `fotomaton/` y `menu/`: el Fotomatón y el menú.
- `musica/` y `trivial/`: ¿Qué suena? y ¿Quién sabe más?. Sus reglas están en `reglas.js` de cada una.
- `herramientas/`: lo que dibuja los marcos, las portadas y los monstruos, prepara las imágenes de Borrones, busca las canciones
  (`resolver.py`), monta las preguntas (`hacer_preguntas.py`) y la celebración final común (`fiesta.js`).
- `pruebas/`: reglas con `node --test pruebas/*.test.js` y partidas completas con Playwright y Chrome. `espaldas` es un borrador
  de otro juego que no sale en el menú.

## Autoría

Diseñado por Francisco López Cacheda y construido con asistencia de IA (Claude). Las tipografías son Caveat Brush y Figtree
(SIL OFL, en `LICENCIAS/`) y el código QR lo genera qrcode-generator, de Kazuhiko Arase (MIT). Las imágenes de muestra de
Borrones (y las que se ven en su animación) son de [Noto Emoji](https://github.com/googlefonts/noto-emoji), de Google, con
licencia Apache 2.0.

<a href="https://kchda.pacocacheda.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/kchda-oscuro.svg"><img src="docs/kchda-claro.svg" alt="KCHDA" height="26"></picture></a>
