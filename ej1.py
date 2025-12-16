"""
Sistema Experto con Aprendizaje por Experiencia - Versión Mejorada
Sistema basado en reglas con árbol de decisión, memoria persistente y retroalimentación
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
import re

# ---------------------------
# CONFIGURACIÓN INICIAL
# ---------------------------
MEMORY_FILE = "memoria_aprendizaje.json"
KNOWLEDGE_FILE = "arbol_conocimiento.json"

# ---------------------------
# CLASE PARA GESTIÓN DE MEMORIA
# ---------------------------
class MemoryManager:
    def __init__(self):
        self.memory_file = MEMORY_FILE
        self.knowledge_file = KNOWLEDGE_FILE
        self.memory_data = self.load_memory()
        self.knowledge_tree = self.load_knowledge()
    
    def load_memory(self) -> Dict:
        """Carga la memoria de aprendizaje desde JSON"""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return self.create_default_memory()
        return self.create_default_memory()
    
    def load_knowledge(self) -> Dict:
        """Carga el árbol de conocimiento desde JSON"""
        if os.path.exists(self.knowledge_file):
            try:
                with open(self.knowledge_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return self.create_default_knowledge()
        return self.create_default_knowledge()
    
    def create_default_memory(self) -> Dict:
        """Crea una estructura de memoria por defecto"""
        return {
            "rutas_acertadas": {},
            "rutas_fallidas": {},
            "correcciones_usuario": {},
            "conteo_aciertos": 0,
            "conteo_fallos": 0,
            "historial": [],
            "estadisticas": {
                "total_consultas": 0,
                "porcentaje_acierto": 0.0,
                "ultima_actualizacion": datetime.now().isoformat()
            }
        }
    
    def create_default_knowledge(self) -> Dict:
        """Crea un árbol de conocimiento por defecto"""
        return {
            "id": "root",
            "pregunta": "¿En qué área necesitas ayuda?",
            "keywords": ["diagnóstico", "salud", "síntomas", "riesgos", "tecnología", "problema"],
            "opciones": {
                "diagnóstico": {
                    "id": "diag_1",
                    "pregunta": "¿Tienes algún síntoma específico?",
                    "keywords": ["síntoma", "dolor", "fiebre", "malestar"],
                    "peso": 1.0,
                    "aciertos": 0,
                    "intentos": 0,
                    "opciones": {
                        "fiebre": {
                            "id": "diag_fiebre",
                            "pregunta": "¿La fiebre es alta (>38°C) o moderada?",
                            "keywords": ["temperatura", "alta", "moderada"],
                            "peso": 1.0,
                            "aciertos": 0,
                            "intentos": 0,
                            "opciones": {
                                "alta": {
                                    "id": "concl_fiebre_alta",
                                    "conclusion": "Fiebre alta podría indicar infección. Se recomienda consulta médica y antipiréticos.",
                                    "peso": 1.0,
                                    "aciertos": 0,
                                    "intentos": 0
                                },
                                "moderada": {
                                    "id": "concl_fiebre_moderada",
                                    "conclusion": "Fiebre moderada. Descansa, hidrátate y monitorea la temperatura.",
                                    "peso": 1.0,
                                    "aciertos": 0,
                                    "intentos": 0
                                }
                            }
                        },
                        "dolor cabeza": {
                            "id": "diag_dolor_cabeza",
                            "pregunta": "¿El dolor es pulsante o constante?",
                            "keywords": ["cefalea", "migraña", "tensión"],
                            "peso": 1.0,
                            "aciertos": 0,
                            "intentos": 0,
                            "opciones": {
                                "pulsante": {
                                    "id": "concl_migraña",
                                    "conclusion": "Posible migraña. Evita luces fuertes y sonidos altos. Considera analgésicos.",
                                    "peso": 1.0,
                                    "aciertos": 0,
                                    "intentos": 0
                                },
                                "constante": {
                                    "id": "concl_tension",
                                    "conclusion": "Dolor por tensión. Relajación y estiramientos pueden ayudar.",
                                    "peso": 1.0,
                                    "aciertos": 0,
                                    "intentos": 0
                                }
                            }
                        }
                    }
                },
                "tecnología": {
                    "id": "tech_1",
                    "pregunta": "¿Qué tipo de problema tecnológico tienes?",
                    "keywords": ["software", "hardware", "red", "rendimiento"],
                    "peso": 1.0,
                    "aciertos": 0,
                    "intentos": 0,
                    "opciones": {
                        "software": {
                            "id": "tech_software",
                            "conclusion": "Problema de software. Reinstala la aplicación o actualiza los controladores.",
                            "peso": 1.0,
                            "aciertos": 0,
                            "intentos": 0
                        },
                        "hardware": {
                            "id": "tech_hardware",
                            "conclusion": "Posible falla de hardware. Verifica conexiones y considera diagnóstico profesional.",
                            "peso": 1.0,
                            "aciertos": 0,
                            "intentos": 0
                        }
                    }
                },
                "riesgos": {
                    "id": "risk_1",
                    "pregunta": "¿El riesgo es inminente o potencial?",
                    "keywords": ["inmediato", "futuro", "probabilidad"],
                    "peso": 1.0,
                    "aciertos": 0,
                    "intentos": 0,
                    "opciones": {
                        "inminente": {
                            "id": "concl_riesgo_inminente",
                            "conclusion": "Riesgo inminente. Toma medidas preventivas inmediatas y notifica a las autoridades si es necesario.",
                            "peso": 1.0,
                            "aciertos": 0,
                            "intentos": 0
                        },
                        "potencial": {
                            "id": "concl_riesgo_potencial",
                            "conclusion": "Riesgo potencial. Desarrolla un plan de mitigación y monitorea indicadores.",
                            "peso": 1.0,
                            "aciertos": 0,
                            "intentos": 0
                        }
                    }
                }
            }
        }
    
    def save_memory(self):
        """Guarda la memoria en el archivo JSON"""
        self.memory_data["estadisticas"]["ultima_actualizacion"] = datetime.now().isoformat()
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.memory_data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando memoria: {e}")
    
    def save_knowledge(self):
        """Guarda el árbol de conocimiento en JSON"""
        try:
            with open(self.knowledge_file, 'w', encoding='utf-8') as f:
                json.dump(self.knowledge_tree, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando conocimiento: {e}")
    
    def register_interaction(self, ruta: List[str], fue_acertada: bool, correccion: str = None):
        """Registra una interacción en la memoria"""
        ruta_key = "->".join(ruta)
        
        if fue_acertada:
            # Incrementar contadores de aciertos
            self.memory_data["conteo_aciertos"] += 1
            if ruta_key not in self.memory_data["rutas_acertadas"]:
                self.memory_data["rutas_acertadas"][ruta_key] = 0
            self.memory_data["rutas_acertadas"][ruta_key] += 1
            
            # Actualizar pesos en el árbol de conocimiento
            self.update_weights(ruta, True)
        else:
            # Incrementar contadores de fallos
            self.memory_data["conteo_fallos"] += 1
            if ruta_key not in self.memory_data["rutas_fallidas"]:
                self.memory_data["rutas_fallidas"][ruta_key] = 0
            self.memory_data["rutas_fallidas"][ruta_key] += 1
            
            # Registrar corrección si existe
            if correccion:
                self.memory_data["correcciones_usuario"][ruta_key] = correccion
            
            # Actualizar pesos en el árbol de conocimiento
            self.update_weights(ruta, False)
        
        # Registrar en historial
        self.memory_data["historial"].append({
            "fecha": datetime.now().isoformat(),
            "ruta": ruta,
            "acertada": fue_acertada,
            "correccion": correccion
        })
        
        # Actualizar estadísticas
        total = self.memory_data["conteo_aciertos"] + self.memory_data["conteo_fallos"]
        if total > 0:
            self.memory_data["estadisticas"]["porcentaje_acierto"] = (
                self.memory_data["conteo_aciertos"] / total * 100
            )
        self.memory_data["estadisticas"]["total_consultas"] = total
        
        self.save_memory()
        self.save_knowledge()
    
    def update_weights(self, ruta: List[str], fue_acertada: bool):
        """Actualiza los pesos en el árbol de conocimiento basado en la retroalimentación"""
        current_node = self.knowledge_tree
        incremento = 0.1 if fue_acertada else -0.15
        
        for i, paso in enumerate(ruta):
            if i == 0 and paso in current_node.get("opciones", {}):
                # Nivel raíz
                node = current_node["opciones"][paso]
                node["intentos"] = node.get("intentos", 0) + 1
                if fue_acertada:
                    node["aciertos"] = node.get("aciertos", 0) + 1
                node["peso"] = max(0.1, min(2.0, node.get("peso", 1.0) + incremento))
                current_node = node
            elif "opciones" in current_node and paso in current_node["opciones"]:
                # Nodos intermedios
                node = current_node["opciones"][paso]
                node["intentos"] = node.get("intentos", 0) + 1
                if fue_acertada:
                    node["aciertos"] = node.get("aciertos", 0) + 1
                node["peso"] = max(0.1, min(2.0, node.get("peso", 1.0) + incremento))
                current_node = node
    
    def get_best_option(self, node: Dict, user_input: str) -> Tuple[str, float]:
        """Encuentra la mejor opción basada en pesos y coincidencias"""
        if "opciones" not in node:
            return None, 0.0
        
        tokens = self.tokenize_text(user_input)
        best_option = None
        best_score = -1.0
        
        for option_key, option_data in node["opciones"].items():
            # Calcular score basado en coincidencia de tokens
            option_tokens = self.tokenize_text(option_key)
            keyword_score = len(set(tokens) & set(option_tokens)) / max(len(option_tokens), 1)
            
            # Combinar con peso de aprendizaje
            weight = option_data.get("peso", 1.0)
            final_score = keyword_score * weight
            
            if final_score > best_score:
                best_score = final_score
                best_option = option_key
        
        return best_option, best_score
    
    def tokenize_text(self, text: str) -> List[str]:
        """Tokeniza el texto para comparación"""
        text = text.lower()
        text = re.sub(r"[^a-záéíóúüñ0-9\s]", " ", text)
        return [tok for tok in text.split() if len(tok) > 1]

# ---------------------------
# INTERFAZ GRÁFICA MEJORADA
# ---------------------------
class ExpertSystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Experto con Aprendizaje")
        self.root.geometry("1000x750")
        self.root.configure(bg="#2c3e50")
        
        # Inicializar gestor de memoria
        self.memory = MemoryManager()
        
        # Variables de estado
        self.current_node = None
        self.current_path = []
        self.waiting_feedback = False
        self.waiting_correction = False
        self.last_conclusion = ""
        
        # Configurar interfaz
        self.setup_ui()
        self.show_welcome()
    
    def setup_ui(self):
        # Frame principal
        main_frame = tk.Frame(self.root, bg="#34495e")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Cabecera
        header_frame = tk.Frame(main_frame, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        header_frame.pack_propagate(False)
        
        tk.Label(
            header_frame,
            text="🤖 Sistema Experto Inteligente",
            font=("Arial", 22, "bold"),
            fg="#ecf0f1",
            bg="#2c3e50"
        ).pack(pady=20)
        
        # Frame de conversación
        conv_frame = tk.Frame(main_frame, bg="#ecf0f1", relief=tk.RIDGE, bd=2)
        conv_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Área de conversación
        self.conversation_text = scrolledtext.ScrolledText(
            conv_frame,
            wrap=tk.WORD,
            font=("Arial", 11),
            bg="white",
            fg="#2c3e50",
            padx=15,
            pady=15,
            state=tk.DISABLED,
            relief=tk.FLAT,
            height=20
        )
        self.conversation_text.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Configurar tags para diferentes tipos de mensajes
        self.conversation_text.tag_config("system", foreground="#16a085", font=("Arial", 11, "bold"))
        self.conversation_text.tag_config("user", foreground="#3498db", font=("Arial", 11))
        self.conversation_text.tag_config("conclusion", foreground="#e74c3c", font=("Arial", 11, "bold"))
        self.conversation_text.tag_config("warning", foreground="#f39c12", font=("Arial", 11))
        self.conversation_text.tag_config("success", foreground="#27ae60", font=("Arial", 11))
        
        # Frame de botones de opciones
        self.options_frame = tk.Frame(main_frame, bg="#34495e")
        self.options_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Frame de entrada
        input_frame = tk.Frame(main_frame, bg="#34495e")
        input_frame.pack(fill=tk.X)
        
        self.user_input = tk.Entry(
            input_frame,
            font=("Arial", 12),
            bg="white",
            fg="#2c3e50",
            relief=tk.SUNKEN,
            bd=2
        )
        self.user_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.user_input.bind("<Return>", lambda e: self.process_input())
        
        send_button = tk.Button(
            input_frame,
            text="Enviar",
            command=self.process_input,
            bg="#3498db",
            fg="white",
            font=("Arial", 11, "bold"),
            relief=tk.RAISED,
            padx=20,
            cursor="hand2"
        )
        send_button.pack(side=tk.RIGHT)
        
        # Frame de control
        control_frame = tk.Frame(main_frame, bg="#34495e")
        control_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Botones de control
        buttons = [
            ("📊 Estadísticas", self.show_statistics),
            ("🔄 Reiniciar", self.reset_conversation),
            ("💾 Guardar", self.save_state),
            ("📋 Historial", self.show_history),
            ("🌳 Ver Árbol", self.show_knowledge_tree)
        ]
        
        for text, command in buttons:
            btn = tk.Button(
                control_frame,
                text=text,
                command=command,
                bg="#7f8c8d",
                fg="white",
                font=("Arial", 10),
                relief=tk.RAISED,
                padx=15,
                pady=5,
                cursor="hand2"
            )
            btn.pack(side=tk.LEFT, padx=5)
    
    def add_message(self, sender: str, message: str, tag: str = None):
        """Añade un mensaje al área de conversación"""
        self.conversation_text.config(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime("%H:%M")
        
        if sender == "Sistema":
            prefix = f"[{timestamp}] 🤖 Sistema: "
            tag = tag or "system"
        elif sender == "Usuario":
            prefix = f"[{timestamp}] 👤 Tú: "
            tag = tag or "user"
        else:
            prefix = f"[{timestamp}] ℹ️ {sender}: "
        
        self.conversation_text.insert(tk.END, prefix, tag)
        self.conversation_text.insert(tk.END, message + "\n\n")
        self.conversation_text.config(state=tk.DISABLED)
        self.conversation_text.see(tk.END)
    
    def show_welcome(self):
        """Muestra mensaje de bienvenida"""
        welcome_msg = (
            "¡Bienvenido al Sistema Experto Inteligente!\n\n"
            "Este sistema aprende de tus respuestas para mejorar sus recomendaciones.\n"
            "Puedo ayudarte en áreas como:\n"
            "• Diagnóstico de síntomas\n"
            "• Problemas tecnológicos\n"
            "• Evaluación de riesgos\n\n"
            "Escribe tu consulta o selecciona un área para comenzar..."
        )
        self.add_message("Sistema", welcome_msg)
        self.show_initial_options()
    
    def show_initial_options(self):
        """Muestra las opciones iniciales"""
        self.clear_options()
        root_node = self.memory.knowledge_tree
        
        if "opciones" in root_node:
            options = list(root_node["opciones"].keys())
            for option in options:
                btn = tk.Button(
                    self.options_frame,
                    text=option.upper(),
                    command=lambda opt=option: self.select_option(opt),
                    bg="#3498db",
                    fg="white",
                    font=("Arial", 10, "bold"),
                    relief=tk.RAISED,
                    padx=20,
                    pady=10,
                    cursor="hand2"
                )
                btn.pack(side=tk.LEFT, padx=5)
    
    def clear_options(self):
        """Limpia los botones de opciones"""
        for widget in self.options_frame.winfo_children():
            widget.destroy()
    
    def select_option(self, option: str):
        """Procesa la selección de una opción"""
        self.user_input.delete(0, tk.END)
        self.user_input.insert(0, option)
        self.process_input()
    
    def process_input(self):
        """Procesa la entrada del usuario"""
        user_text = self.user_input.get().strip()
        if not user_text:
            return
        
        self.add_message("Usuario", user_text)
        self.user_input.delete(0, tk.END)
        
        if self.waiting_feedback:
            self.process_feedback(user_text)
        elif self.waiting_correction:
            self.process_correction(user_text)
        else:
            self.process_normal_input(user_text)
    
    def process_normal_input(self, user_text: str):
        """Procesa entrada normal del usuario"""
        tokens = self.memory.tokenize_text(user_text)
        
        if self.current_node is None:
            # Estamos en el nodo raíz
            best_option, score = self.memory.get_best_option(
                self.memory.knowledge_tree, user_text
            )
            
            if best_option and score > 0.3:
                self.current_path = [best_option]
                self.current_node = self.memory.knowledge_tree["opciones"][best_option]
                self.process_node()
            else:
                self.add_message("Sistema", "No entiendo tu consulta. Por favor, selecciona una opción:", "warning")
                self.show_initial_options()
        else:
            # Procesar respuesta en el nodo actual
            if "opciones" in self.current_node:
                best_option, score = self.memory.get_best_option(self.current_node, user_text)
                
                if best_option and score > 0.3:
                    self.current_path.append(best_option)
                    next_node = self.current_node["opciones"][best_option]
                    
                    if "conclusion" in next_node:
                        # Hemos llegado a una conclusión
                        self.last_conclusion = next_node["conclusion"]
                        self.add_message("Sistema", f"Mi conclusión es:\n\n{self.last_conclusion}", "conclusion")
                        self.ask_feedback()
                        self.current_node = None
                    else:
                        # Continuar con el siguiente nodo
                        self.current_node = next_node
                        self.process_node()
                else:
                    self.add_message("Sistema", "No entiendo tu respuesta. Por favor, selecciona una opción:", "warning")
                    self.show_current_options()
            else:
                # Nodo sin opciones (debería ser una conclusión)
                self.add_message("Sistema", "Ha ocurrido un error en el flujo.", "warning")
                self.reset_conversation()
    
    def process_node(self):
        """Procesa el nodo actual y muestra sus opciones"""
        if "pregunta" in self.current_node:
            self.add_message("Sistema", self.current_node["pregunta"])
        
        if "opciones" in self.current_node:
            self.show_current_options()
        else:
            self.add_message("Sistema", "No hay más opciones disponibles.", "warning")
    
    def show_current_options(self):
        """Muestra las opciones del nodo actual"""
        self.clear_options()
        
        if "opciones" not in self.current_node:
            return
        
        options = list(self.current_node["opciones"].keys())
        
        # Ordenar por peso (mayor primero)
        options.sort(key=lambda opt: self.current_node["opciones"][opt].get("peso", 1.0), reverse=True)
        
        for option in options:
            node_data = self.current_node["opciones"][option]
            weight = node_data.get("peso", 1.0)
            attempts = node_data.get("intentos", 0)
            hits = node_data.get("aciertos", 0)
            
            # Color basado en peso
            if weight > 1.2:
                color = "#27ae60"  # Verde para opciones con buen historial
            elif weight < 0.8:
                color = "#e74c3c"  # Rojo para opciones con mal historial
            else:
                color = "#3498db"  # Azul para opciones neutras
            
            # Texto del botón con estadísticas
            btn_text = f"{option.upper()}"
            if attempts > 0:
                accuracy = (hits / attempts * 100) if attempts > 0 else 0
                btn_text += f" ({accuracy:.0f}%)"
            
            btn = tk.Button(
                self.options_frame,
                text=btn_text,
                command=lambda opt=option: self.select_option(opt),
                bg=color,
                fg="white",
                font=("Arial", 9, "bold"),
                relief=tk.RAISED,
                padx=15,
                pady=8,
                cursor="hand2"
            )
            btn.pack(side=tk.LEFT, padx=3, pady=2)
    
    def ask_feedback(self):
        """Pide retroalimentación al usuario sobre la conclusión"""
        self.add_message("Sistema", "¿Fue correcta mi conclusión? (responde 'sí' o 'no')", "warning")
        self.waiting_feedback = True
        self.clear_options()
    
    def process_feedback(self, feedback: str):
        """Procesa la retroalimentación del usuario"""
        feedback = feedback.lower().strip()
        
        if feedback in ["sí", "si", "yes", "y", "correcto", "correcta"]:
            self.add_message("Sistema", "¡Gracias por confirmar! He reforzado esta ruta de aprendizaje.", "success")
            self.memory.register_interaction(self.current_path, True)
            self.waiting_feedback = False
            self.ask_new_consultation()
        
        elif feedback in ["no", "n", "incorrecto", "incorrecta"]:
            self.add_message("Sistema", "Lamento haber errado. ¿Cuál sería la conclusión correcta?", "warning")
            self.waiting_feedback = False
            self.waiting_correction = True
        
        else:
            self.add_message("Sistema", "Por favor, responde 'sí' o 'no'.", "warning")
    
    def process_correction(self, correction: str):
        """Procesa la corrección del usuario"""
        self.add_message("Sistema", f"Gracias por la corrección. He aprendido que la respuesta correcta es: {correction}", "success")
        self.memory.register_interaction(self.current_path, False, correction)
        self.waiting_correction = False
        self.ask_new_consultation()
    
    def ask_new_consultation(self):
        """Pregunta si el usuario quiere hacer otra consulta"""
        self.add_message("Sistema", "¿Te gustaría hacer otra consulta? (sí/no)", "system")
        
        self.clear_options()
        
        yes_btn = tk.Button(
            self.options_frame,
            text="SÍ",
            command=self.reset_conversation,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.RAISED,
            padx=20,
            pady=10,
            cursor="hand2"
        )
        yes_btn.pack(side=tk.LEFT, padx=10)
        
        no_btn = tk.Button(
            self.options_frame,
            text="NO",
            command=self.root.quit,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.RAISED,
            padx=20,
            pady=10,
            cursor="hand2"
        )
        no_btn.pack(side=tk.LEFT, padx=10)
    
    def reset_conversation(self):
        """Reinicia la conversación"""
        self.current_node = None
        self.current_path = []
        self.waiting_feedback = False
        self.waiting_correction = False
        self.last_conclusion = ""
        
        self.conversation_text.config(state=tk.NORMAL)
        self.conversation_text.delete(1.0, tk.END)
        self.conversation_text.config(state=tk.DISABLED)
        
        self.clear_options()
        self.show_welcome()
    
    def show_statistics(self):
        """Muestra estadísticas del sistema"""
        stats = self.memory.memory_data["estadisticas"]
        rutas_acertadas = len(self.memory.memory_data["rutas_acertadas"])
        rutas_fallidas = len(self.memory.memory_data["rutas_fallidas"])
        
        stats_text = (
            "📊 ESTADÍSTICAS DEL SISTEMA\n\n"
            f"• Total de consultas: {stats['total_consultas']}\n"
            f"• Porcentaje de acierto: {stats['porcentaje_acierto']:.1f}%\n"
            f"• Rutas aprendidas (acertadas): {rutas_acertadas}\n"
            f"• Rutas corregidas (fallidas): {rutas_fallidas}\n"
            f"• Última actualización: {stats['ultima_actualizacion'][:19].replace('T', ' ')}\n"
            f"• Total en memoria: {len(self.memory.memory_data['historial'])} interacciones"
        )
        
        messagebox.showinfo("Estadísticas del Sistema", stats_text)
    
    def show_history(self):
        """Muestra el historial de interacciones"""
        if not self.memory.memory_data["historial"]:
            messagebox.showinfo("Historial", "Aún no hay historial de interacciones.")
            return
        
        history_window = tk.Toplevel(self.root)
        history_window.title("Historial de Interacciones")
        history_window.geometry("800x500")
        history_window.configure(bg="#34495e")
        
        # Treeview para mostrar el historial
        tree = ttk.Treeview(history_window, columns=("Fecha", "Ruta", "Resultado", "Corrección"), show="headings")
        
        # Configurar columnas
        tree.heading("Fecha", text="Fecha")
        tree.heading("Ruta", text="Ruta")
        tree.heading("Resultado", text="Resultado")
        tree.heading("Corrección", text="Corrección")
        
        tree.column("Fecha", width=150)
        tree.column("Ruta", width=300)
        tree.column("Resultado", width=100)
        tree.column("Corrección", width=200)
        
        # Añadir scrollbar
        scrollbar = ttk.Scrollbar(history_window, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Añadir datos
        for item in reversed(self.memory.memory_data["historial"][-50:]):  # Últimas 50 interacciones
            fecha = item["fecha"][:19].replace("T", " ")
            ruta = " → ".join(item["ruta"])
            resultado = "✅" if item["acertada"] else "❌"
            correccion = item.get("correccion", "N/A")
            
            tree.insert("", 0, values=(fecha, ruta, resultado, correccion))
    
    def show_knowledge_tree(self):
        """Muestra una representación del árbol de conocimiento"""
        tree_window = tk.Toplevel(self.root)
        tree_window.title("Árbol de Conocimiento")
        tree_window.geometry("600x400")
        tree_window.configure(bg="#34495e")
        
        text_area = scrolledtext.ScrolledText(
            tree_window,
            wrap=tk.WORD,
            font=("Courier", 9),
            bg="white",
            fg="#2c3e50",
            padx=10,
            pady=10
        )
        text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        def print_node(node, level=0, prefix=""):
            result = []
            indent = "  " * level
            
            if "pregunta" in node:
                result.append(f"{indent}{prefix}❓ {node['pregunta']}")
                if "opciones" in node:
                    for key, child in node["opciones"].items():
                        weight = child.get("peso", 1.0)
                        attempts = child.get("intentos", 0)
                        hits = child.get("aciertos", 0)
                        accuracy = (hits/attempts*100) if attempts > 0 else 0
                        
                        result.append(f"{indent}  ├─ [{key}] (peso: {weight:.2f}, acierto: {accuracy:.0f}%)")
                        result.extend(print_node(child, level + 2, "└─ "))
            
            elif "conclusion" in node:
                result.append(f"{indent}{prefix}✅ {node['conclusion'][:50]}...")
            
            return result
        
        tree_text = ["ÁRBOL DE CONOCIMIENTO", "="*50, ""]
        tree_text.extend(print_node(self.memory.knowledge_tree))
        
        text_area.insert(1.0, "\n".join(tree_text))
        text_area.config(state=tk.DISABLED)
    
    def save_state(self):
        """Guarda el estado actual del sistema"""
        self.memory.save_memory()
        self.memory.save_knowledge()
        self.add_message("Sistema", "Estado guardado correctamente en memoria.", "success")

# ---------------------------
# FUNCIÓN PRINCIPAL
# ---------------------------
def main():
    root = tk.Tk()
    app = ExpertSystemGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()