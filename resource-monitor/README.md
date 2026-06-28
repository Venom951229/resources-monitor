# Monitor de Recursos

Widget flotante para Fedora 44 / GNOME 50 que muestra en tiempo real:

- **CPU** - porcentaje de uso
- **RAM** - porcentaje de uso
- **Red** - velocidad de descarga y subida

## Temas

| Tema       | Descripción                         |
|------------|-------------------------------------|
| Claro      | Fondo blanco clásico                |
| Oscuro     | Fondo oscuro                        |
| Auto       | Sigue el tema del sistema           |
| Liquid Glass | Estilo iOS 26 (efecto cristal)    |
| Material You  | Estilo Google Material Design    |

## Características

- Widget flotante que siempre está en primer plano
- Se oculta automáticamente cuando un reproductor de video está en pantalla completa
- Transparencia ajustable (25% - 100%)
- Arrastrable a cualquier posición
- Persiste la configuración entre sesiones
- Inicio automático con la sesión de GNOME

## Instalación

```bash
cd resource-monitor
chmod +x install.sh
./install.sh
```

## Requisitos

- Python 3.14+
- python3-psutil
- python3-gobject (GTK3)
- Fedora 44 / GNOME 50 (recomendado)

## Uso manual

```bash
python3 monitor.py
```

O después de instalar:

```bash
resource-monitor
```

## Atajos

- **Click izquierdo + arrastrar**: mover el widget
- **Click en "Tema"**: cambiar tema
- **Slider de opacidad**: ajustar transparencia
