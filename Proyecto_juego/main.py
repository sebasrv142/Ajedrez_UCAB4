import pygame
import globales as gb
# Agregamos pantallas_previa a la lista de importación desde el paquete pantallas
from pantallas import (
    bienvenida, 
    menu, 
    creditos, 
    registro, 
    login, 
    juego, 
    reportes_visual, 
    pantallas_previa
)

def ejecutar_sistema():
    pygame.init()
    # Inicializamos el mezclador de música
    pygame.mixer.init()
    
    ventana = pygame.display.set_mode((gb.ANCHO_VENTANA, gb.ALTO_VENTANA))
    pygame.display.set_caption("SISTEMA DE AJEDREZ Y ODS - SEBASTIAN RIVAS")
    
    # --- CONFIGURACIÓN DE MÚSICA DE FONDO ---
    try:
        # Cargamos el archivo (asegúrate de que exista en la carpeta assets)
        pygame.mixer.music.load("assets/musica.mp3") 
        # Ajustamos el volumen (0.3 es un nivel suave para fondo)
        pygame.mixer.music.set_volume(0.3)
        # Reproducimos en bucle infinito (-1) con un desvanecimiento inicial de 2 segundos
        pygame.mixer.music.play(-1, fade_ms=2000)
    except pygame.error:
        print("Aviso: No se pudo cargar el archivo de música en assets/musica_fondo.mp3")
    # ----------------------------------------

    # Primera pantalla del sistema
    bienvenida.ejecutar(ventana)
    
    estado = "MENU"
    ejecutando = True
    
    while ejecutando:
        # Coherencia TOTAL: Todos los módulos usan la función .ejecutar(ventana)
        if estado == "MENU":
            estado = menu.ejecutar(ventana)
        
        elif estado == "REGISTRO":
            estado = registro.ejecutar(ventana)
            
        elif estado == "LOGIN":
            estado = login.ejecutar(ventana)
                
        elif estado == "JUEGO":
            # Llamada coherente al módulo juego dentro de pantallas
            estado = juego.ejecutar(ventana)
            
        elif estado == "REPORTES":
            # Llamada coherente al módulo reportes dentro de pantallas
            estado = reportes_visual.ejecutar(ventana)
            
        elif estado == "CREDITOS":
            creditos.ejecutar(ventana)
            estado = "MENU"
            
        elif estado == "SALIR":
            ejecutando = False

    # Al salir del bucle, detenemos la música y cerramos
    pygame.mixer.music.stop()
    pygame.quit()

if __name__ == "__main__":
    ejecutar_sistema()