import os
import time
import platform
import json
import signal
import sys
import subprocess
from pathlib import Path
import tempfile

class MouseJiggler:
    def __init__(self):
        self.config_file = Path.home() / ".mouse_jiggler_config.json"
        self.movement_offset = 2
        self.sleep_duration = 2  # segundos entre movimentos
        self.current_position = {"x": 0, "y": 0}
        self.running = True
        self.sistema = platform.system()
        self.metodo_usado = None
        
        # Configurar handler para interrupção
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handler para interrupção suave"""
        print(f"\n[INFO] Recebido sinal {signum}, finalizando...")
        self.running = False
    
    def detectar_ambiente(self):
        """Detecta o ambiente gráfico"""
        if self.sistema == "Linux":
            if os.environ.get("WAYLAND_DISPLAY"):
                return "linux-wayland"
            if os.environ.get("DISPLAY"):
                return "linux-x11"
        elif self.sistema == "Windows":
            return "windows"
        elif self.sistema == "Darwin":
            return "macos"
        return "desconhecido"
    
    def verificar_metodos_disponiveis(self):
        """Verifica quais métodos estão disponíveis para mover o mouse"""
        metodos = []
        
        # 1. ydotool (Wayland)
        try:
            subprocess.run(["ydotoold", "--help"], capture_output=True, check=True)
            metodos.append("ydotool")
        except:
            pass
        
        # 2. swaymsg (para Sway)
        try:
            result = subprocess.run(["swaymsg", "--version"], capture_output=True, check=True, text=True)
            if "sway" in result.stdout.lower():
                metodos.append("swaymsg")
        except:
            pass
        
        return metodos
    
    def mover_mouse_ydotool(self, dx, dy):
        """Move mouse usando ydotool (movimento relativo)"""
        try:
            subprocess.run(["ydotool", "mousemove_relative", str(dx), str(dy)], check=True)
            return True
        except Exception as e:
            print(f"[ERRO] Falha ao mover mouse com ydotool: {e}")
            return False
    
    def mover_mouse_swaymsg(self, dx, dy):
        """Move mouse usando swaymsg (movimento relativo)"""
        try:
            subprocess.run(["swaymsg", "seat", "*", "cursor", "move", str(dx), str(dy)], 
                         check=True, capture_output=True)
            return True
        except:
            return False
    
    def mover_mouse_relativo(self, dx, dy):
        """Movimento relativo usando método disponível"""
        if self.metodo_usado == "ydotool":
            return self.mover_mouse_ydotool(dx, dy)
        elif self.metodo_usado == "swaymsg":
            return self.mover_mouse_swaymsg(dx, dy)
        return False
    
    def mostrar_instrucoes_instalacao(self):
        """Mostra instruções para instalar ferramentas necessárias"""
        print("\n" + "="*60)
        print("🔧 INSTRUÇÕES PARA WAYLAND")
        print("="*60)
        print("Para funcionar no Wayland, instale uma dessas opções:")
        print()
        print("OPÇÃO 1 - ydotool (Recomendado):")
        print("  sudo apt install ydotool")
        print("  sudo ydotoold &  # rodar em background")
        print()
        print("OPÇÃO 2 - swaymsg (se estiver usando Sway):")
        print("  sudo apt install sway  # já inclui swaymsg")
        print("="*60)
    
    def simular_movimento_fake(self):
        """Simula movimento apenas para demonstração"""
        print("[DEMO] Simulando movimento (mouse não se move realmente)")
        return True
    
    def salvar_posicao(self, x, y):
        """Salva a posição atual em arquivo"""
        try:
            config = {
                "last_position": {"x": x, "y": y},
                "timestamp": time.time(),
                "sistema": self.sistema,
                "metodo": self.metodo_usado
            }
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"[AVISO] Não foi possível salvar posição: {e}")
    
    def carregar_posicao_salva(self):
        """Carrega a última posição salva"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    return config.get("last_position", {"x": 500, "y": 300})
        except Exception as e:
            print(f"[AVISO] Não foi possível carregar posição salva: {e}")
        
        return {"x": 500, "y": 300}
    
    def inicializar_posicao(self):
        """Inicializa a posição do mouse"""
        pos_salva = self.carregar_posicao_salva()
        self.current_position = pos_salva
        print(f"[INFO] Posição de referência: {pos_salva['x']}, {pos_salva['y']}")
        self.salvar_posicao(self.current_position['x'], self.current_position['y'])
    
    def executar_jiggle(self):
        """Executa um movimento de jiggle"""
        x = self.current_position['x']
        y = self.current_position['y']
        
        # Movimento relativo
        sucesso = self.mover_mouse_relativo(self.movement_offset, self.movement_offset)
        time.sleep(0.1)
        sucesso &= self.mover_mouse_relativo(-self.movement_offset, -self.movement_offset)
        
        return sucesso
    
    def executar(self):
        """Executa o mouse jiggler"""
        ambiente = self.detectar_ambiente()
        
        print(f"[INFO] Sistema detectado: {self.sistema}")
        print(f"[INFO] Ambiente gráfico: {ambiente}")
        
        if ambiente == "linux-wayland":
            print("[INFO] Wayland detectado - verificando métodos disponíveis...")
            metodos = self.verificar_metodos_disponiveis()
            
            if metodos:
                self.metodo_usado = metodos[0]  # Usa o primeiro disponível
                print(f"[OK] Usando método: {self.metodo_usado}")
            else:
                print("[ERRO] Nenhum método de controle de mouse encontrado para Wayland!")
                self.mostrar_instrucoes_instalacao()
                
                resposta = input("\nContinuar em modo DEMO (não move o mouse)? (s/N): ")
                if resposta.lower() in ['s', 'sim', 'y', 'yes']:
                    self.metodo_usado = "demo"
                else:
                    return
        
        self.inicializar_posicao()
        
        print(f"\n[INFO] Iniciando mouse jiggler...")
        print(f"[INFO] Método usado: {self.metodo_usado}")
        print(f"[INFO] Movimento a cada {self.sleep_duration} segundos")
        print(f"[INFO] Offset de movimento: ±{self.movement_offset} pixels")
        print(f"[INFO] Pressione Ctrl+C para parar")
        
        contador = 0
        falhas_consecutivas = 0
        
        try:
            while self.running:
                time.sleep(self.sleep_duration)
                
                if not self.running:
                    break
                
                if self.metodo_usado == "demo":
                    sucesso = self.simular_movimento_fake()
                else:
                    sucesso = self.executar_jiggle()
                
                if sucesso:
                    contador += 1
                    falhas_consecutivas = 0
                    print(f"[{time.strftime('%H:%M:%S')}] Jiggle #{contador} executado")
                else:
                    falhas_consecutivas += 1
                    print(f"[{time.strftime('%H:%M:%S')}] Falha no jiggle ({falhas_consecutivas})")
                    
                    if falhas_consecutivas >= 3:
                        print("[ERRO] Muitas falhas consecutivas.")
                        if ambiente == "linux-wayland":
                            self.mostrar_instrucoes_instalacao()
                        break
                    
                    time.sleep(5)
        
        except KeyboardInterrupt:
            pass
        
        finally:
            print(f"\n[INFO] Mouse jiggler finalizado após {contador} movimentos")

def main():
    print("=" * 60)
    print("🖱️  Mouse Jiggler para Wayland/X11 - Detecção Automática")
    print("=" * 60)
    
    jiggler = MouseJiggler()
    jiggler.executar()

if __name__ == "__main__":
    main()
