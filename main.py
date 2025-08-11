import time
import subprocess
import pyautogui

def mover_mouse_xdotool(x, y):
    """Move o mouse usando xdotool como alternativa"""
    try:
        subprocess.run(['xdotool', 'mousemove', str(x), str(y)], check=True)
        return True
    except:
        return False

# Endless Loop
while True:
    try:
        # First round
        x, y = pyautogui.position()
        
        # Tentar com pyautogui primeiro
        try:
            pyautogui.moveTo(x + 2, y + 2)
        except:
            # Se falhar, usar xdotool
            mover_mouse_xdotool(x + 2, y + 2)
        
        time.sleep(1)

        # Second Round
        x, y = pyautogui.position()
        
        try:
            pyautogui.moveTo(x - 2, y - 2)
        except:
            mover_mouse_xdotool(x - 2, y - 2)
        
        time.sleep(1)
        
    except KeyboardInterrupt:
        print("Script interrompido pelo usuário")
        break
    except Exception as e:
        print(f"Erro: {e}")
        time.sleep(1)