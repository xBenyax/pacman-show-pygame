# 🟡 Pac-Man SHOW

Adaptación del clásico Pac-Man hecha en Python con Pygame. Tiene estilos gráficos creados desde cero, música y efectos de sonido, power-ups nuevos y un modo **VS multijugador** para dos personas en el mismo teclado.

> Proyecto educativo sin fines de lucro. Pac-Man es una marca de Bandai Namco; este proyecto no está afiliado a ellos.

## 📸 Capturas

| Menú | Un jugador | Modo VS |
|---|---|---|
| ![Menú](screenshots/menu.png) | ![Un jugador](screenshots/juego.png) | ![Modo VS](screenshots/multijugador.png) |

## ✨ Características

- **Modo un jugador:** come todas las bolitas y esquiva a los 6 fantasmas
- **Modo VS para 2 jugadores:** 60 segundos para conseguir más puntos que tu rival
- **Power-ups:**
  - **Velocidad:** te mueves al doble de velocidad
  - **Escudo:** los fantasmas no te hacen daño
  - **Super pastilla:** elimina a un fantasma al tocarlo (en VS, congela a uno y suma puntos)
  - **Imán:** atrae las bolitas cercanas
- **Música de fondo, sonidos de juego y cuenta regresiva** de inicio
- Gráficos y pantallas de victoria y derrota propios

## 🎮 Controles

| Modo | Jugador | Controles |
|---|---|---|
| Un jugador | Pac-Man amarillo | Flechas |
| VS | Jugador 1 (amarillo) | `W` `A` `S` `D` |
| VS | Jugador 2 (azul) | Flechas |

### Reglas del modo VS
- Gana quien tenga más puntos al terminar los 60 segundos (o al acabarse las bolitas)
- Si un fantasma te atrapa, pierdes 10 puntos y quedas fuera 5 segundos; al volver tienes 3 segundos de escudo
- Aparecen más power-ups a medida que sube el puntaje combinado

## 🚀 Cómo ejecutarlo

Requisitos: Python 3.10 o superior (probado con Python 3.13).

1. Clona el repositorio:
   ```bash
   git clone https://github.com/xBenyax/pacman-show-pygame.git
   cd pacman-show-pygame
   ```
2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Inicia el juego:
   ```bash
   python menu.py
   ```

También puedes descargar el ejecutable para Windows desde la sección **Releases** del repositorio, sin necesidad de instalar Python.

## 📁 Estructura del proyecto

```
├── intro.py      → pantalla de introducción
├── menu.py       → menú principal (punto de entrada del juego)
├── main.py       → modo un jugador
├── multi.py      → modo VS multijugador
├── ani.py        → animaciones (Pac-Man, ojos, cuenta regresiva)
├── assets.py     → carga de imágenes y fuentes
├── sounds.py     → carga de música y efectos
└── assets/
    ├── font/     → fuentes
    ├── img/      → imágenes y sprites
    └── sound/    → música y efectos de sonido
```

## 🙏 Créditos

Los estilos gráficos del juego fueron creados desde cero.

| Recurso | Autor / fuente | Licencia |
|---|---|---|
| Música | Pac-Man World Rally | Bajo Terminos de Bandai Namco |
| Efectos de sonido | Pixabay | Bajo Terminos de Pixabay |
| Fuente Pixelada | Press_Start_2P | OFL.txt |

## 👤 Autor

**Alvaro Benjamin Huanca Grimaldez**
[LinkedIn](https://www.linkedin.com/in/alvaro-huancagb) · [GitHub](https://github.com/xBenyax)

**Grupo Error 1198** | Documentación
