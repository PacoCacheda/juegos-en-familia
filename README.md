# Juegos en familia

> Juegos para la tele, hechos en casa, con el móvil o la tableta como mando.
> Sin cuentas, sin anuncios y sin que nada salga de la wifi de casa.

[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-6E5BE8?style=flat-square)](LICENSE)
![Android TV 9 y 12](https://img.shields.io/badge/Android_TV-9_y_12-3ECF8E?style=flat-square)

*[English version](README-EN.md)*

![Garabatos, Borrones y Fotomatón en la tele](docs/pantallas.png)

*Los nombres, el dibujo y la «foto» son inventados.*

En la Navidad de 2025 jugamos en casa a un juego de dibujar que venía con una suscripción. Al año siguiente ya no la
teníamos, así que hice los nuestros.

## Qué hay

| App | Qué es |
|---|---|
| **Garabatos** | Dibujar y adivinar. Palabras por familias y en tres niveles. Los niños juegan con imagen y más tiempo, y los más pequeños pintan sin puntos. |
| **Borrones** | Una imagen aparece poco a poco y gana quien antes grita qué es. Cada casa pone sus imágenes. |
| **Fotomatón** | Fotos con el móvil que salen en la tele con marco. Hay una ruleta de retos. Sin puntos. |
| **Juegos en familia** | La pantalla de la tele que los reúne. Si se instala otro juego, aparece solo. |

## Cómo se juega

Cada animación muestra la tele y el mando uno junto al otro. Los nombres, los dibujos y la «foto» son inventados.

**Juegos en familia**: el menú de la tele; se elige con el mando y se abre con OK. *(Recreado a partir del código: es una pantalla nativa de Android que no se puede grabar desde fuera.)*

![El menú Juegos en familia](docs/menu.gif)

**Garabatos**: uno dibuja en el iPad, la tele lo enseña a la vez y los demás adivinan.

![Una partida de Garabatos](docs/garabatos.gif)

**Borrones**: la imagen aparece poco a poco; cuanto antes se acierta, más puntos.

![Una partida de Borrones](docs/borrones.gif)

**Fotomatón**: foto con el móvil, sale con marco en la tele, y una ruleta de retos.

![El Fotomatón](docs/fotomaton.gif)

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

## Decisiones de diseño

- **Primero la mecánica, luego la pantalla, luego el código.** Cada juego se acordó por escrito y en un guion de pantallas
  antes de programarlo.
- **Nadie mira su móvil.** En los juegos hay un solo mando que se pasa, y el resto mira la tele y grita.
- **La tele no sabe la palabra.** En Garabatos no la recibe mientras está en juego, así que no puede enseñarla por error.
- **Que se corte la wifi no estropea la noche.** La partida sigue donde estaba y las fotos esperan en el móvil.
- **Medir en el aparato real.** Entre el trazo y la respuesta de la tele pasan 47 ms de mediana en un Mi Box 3 y 33 ms en
  una Sony con Android 12. Son lecturas puntuales, no una prueba de rendimiento.

## Límites

- Solo se ha probado en un Xiaomi Mi Box 3 (Android 9) y una Sony BRAVIA (Android 12). El Fotomatón, solo en la Sony.
- Las páginas van por la red local sin cifrar, así que hay que usarlo en una wifi de confianza. Quien esté en ella puede ver
  y borrar las fotos del Fotomatón.
- Borrones no trae imágenes. `herramientas/muestra.py` crea tres familias con ilustraciones libres.
- Los marcos de Fin de año llevan escrito 2027. Se cambian en `herramientas/marcos.py`.

## Probarlo en un ordenador

Hace falta Java.

```bash
mkdir -p out/pc out/pcf out/fotos privado
javac -d out/pc app/src/com/pacocacheda/juego/Servidor.java pruebas/Local.java
java -cp out/pc Local garabatos     # o borrones

javac -d out/pcf fotomaton/src/com/pacocacheda/fotomaton/Servidor.java pruebas/LocalFotos.java
java -cp out/pcf LocalFotos out/fotos
```

| | Tele | Mando |
|---|---|---|
| Garabatos y Borrones | `http://localhost:8080/tele` | `http://localhost:8080/` |
| Fotomatón | `http://localhost:8081/tele` | `http://localhost:8081/` |

## Compilar las apps

```bash
BT=<build-tools 34> PL=<platform-28/android.jar> R8=<r8.jar> bash compilar.sh
```

La primera vez crea una clave de firma en `privado/`, que no se sube. Guárdala: sin ella no se pueden actualizar las apps ya
instaladas. Los juegos solo se ven entre sí si van firmados con la misma clave.

## Carpetas

- `app/`: el motor de Garabatos y Borrones. Las reglas están en `juego.js` y `borrones.js`, sin nada de pantalla.
- `juegos/`: lo propio de cada app (nombre, portada e iconos).
- `fotomaton/` y `menu/`: las otras dos apps.
- `herramientas/`: lo que dibuja los marcos, las portadas y los monstruos, y prepara las imágenes de Borrones.
- `pruebas/`: reglas con `node --test pruebas/*.test.js` y partidas completas con Playwright y Chrome. `espaldas` es un borrador
  de otro juego que no sale en el menú.

## Autoría

Diseñado por Francisco López Cacheda y construido con asistencia de IA (Claude). Las tipografías son Caveat Brush y Figtree
(SIL OFL, en `LICENCIAS/`) y el código QR lo genera qrcode-generator, de Kazuhiko Arase (MIT).

<a href="https://pacocacheda.com/kchda.html"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/kchda-oscuro.svg"><img src="docs/kchda-claro.svg" alt="KCHDA" height="26"></picture></a>
