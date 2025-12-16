"""
Interfaz gráfica profesional para Sistema Experto con memoria básica y control de entrada.
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
import re
import json
from difflib import get_close_matches
from typing import Dict, List, Tuple, Union, Any

# ---------------------------
# UTILIDADES
# ---------------------------
def tokenize(texto: str) -> List[str]:
    texto = texto.lower()
    texto = re.sub(r"[^a-záéíóúüñ0-9\s]", " ", texto)
    return [tok for tok in texto.split() if len(tok) > 1]


def keyword_score(query_tokens: List[str], keywords: List[str]) -> float:
    if not keywords:
        return 0.0
    return len(set(query_tokens) & set(keywords)) / len(set(keywords))


TreeNode = Dict[str, Any]
TreeValue = Union[str, TreeNode]

# ---------------------------
# ÁRBOL DE CONOCIMIENTO
# ---------------------------
knowledge_tree: TreeNode = {
    "id": "root",
    "pregunta": "¿En qué área necesitas apoyo?",
    "keywords": ["diagnóstico", "salud", "síntomas", "riesgos", "impacto", "fallos", "tecnología", "soluciones"],
    "opciones": {
        "diagnóstico": {
            "id": "diag_0",
            "pregunta": "¿Presentas fiebre o cansancio intenso?",
            "keywords": ["fiebre", "temperatura", "cansancio", "salud", "gripe", "malestar"],
            "opciones": {
                "sí": {
                    "id": "diag_1",
                    "pregunta": "¿Tienes dolor muscular o congestión nasal?",
                    "keywords": ["dolor", "muscular", "congestión", "nariz"],
                    "opciones": {
                        "dolor": "Posible cuadro gripal. Descansa, hidrátate y visita a un profesional si empeoras.",
                        "congestión": "Sugiere resfriado común; controla síntomas y consulta si persisten más de 5 días.",
                        "otros": "Síntomas mixtos; seguimiento médico recomendado para diagnóstico certero."
                    }
                },
                "no": {
                    "id": "diag_router_no",
                    "pregunta": "¿Qué síntoma adicional notas?",
                    "keywords": ["ojos", "cabeza", "estómago", "picor", "dolor", "estornudos"],
                    "opciones": {
                        "ojos": {
                            "id": "diag_2",
                            "pregunta": "¿Estornudas o tienes picor de ojos?",
                            "keywords": ["alergia", "estornudos", "picor", "ojos"],
                            "opciones": {
                                "sí": "Podría tratarse de alergia estacional. Considera antihistamínicos y consulta médica.",
                                "no": "Sintomatología leve sin indicador claro; vigila cambios y busca asistencia si aparecen nuevos signos."
                            }
                        },
                        "cabeza": {
                            "id": "diag_3",
                            "pregunta": "¿Tienes dolor de cabeza?",
                            "keywords": ["dolor", "cabeza", "cefalea"],
                            "opciones": {
                                "sí": "Podría tratarse de un malestar general. Prioriza descanso, hidratación y visita médica si persiste.",
                                "no": "Sintomatología leve sin indicador claro; vigila cambios y busca asistencia si aparecen nuevos signos."
                            }
                        },
                        "estómago": {
                            "id": "diag_4",
                            "pregunta": "¿Tienes dolor de estómago?",
                            "keywords": ["dolor", "estómago", "digestivo"],
                            "opciones": {
                                "sí": "Podría tratarse de un malestar digestivo leve. Cuida la alimentación y acude a un profesional si aumenta el dolor.",
                                "no": "Sintomatología leve sin indicador claro; vigila cambios y busca asistencia si aparecen nuevos signos."
                            }
                        },
                        "ninguno": "Sintomatología leve sin indicador claro; vigila cambios y busca asistencia si aparecen nuevos signos."
                    }
                }
            }
        },
        "riesgos": {
            "id": "risk_0",
            "pregunta": "¿Cuál sería el impacto de una falla?",
            "keywords": ["riesgo", "impacto", "fallo", "crítico"],
            "opciones": {
                "alto": {
                    "id": "risk_1",
                    "pregunta": "¿La probabilidad de ocurrencia es alta?",
                    "keywords": ["probabilidad", "frecuencia"],
                    "opciones": {
                        "sí": "Riesgo crítico: implementa mitigaciones inmediatas y planes de contingencia.",
                        "no": "Impacto alto pero poco probable: monitoriza indicadores y prepara respuesta rápida."
                    }
                },
                "medio": "Riesgo moderado: aplica controles preventivos y revisiones periódicas.",
                "bajo": "Riesgo asumible: documenta, haz seguimiento básico y revisa esporádicamente."
            }
        },
        "tecnología": {
            "id": "tech_0",
            "pregunta": "¿Qué priorizas?",
            "keywords": ["tecnología", "solución", "arquitectura", "sistema"],
            "opciones": {
                "rendimiento": {
                    "id": "tech_perf",
                    "pregunta": "¿Requieres respuesta en tiempo real?",
                    "keywords": ["tiempo", "real", "latencia"],
                    "opciones": {
                        "sí": "Opta por caches en memoria, colas ligeras y microservicios especializados.",
                        "no": "Un backend optimizado con balanceo y caché HTTP suele ser suficiente."
                    }
                },
                "escalabilidad": "Usa arquitecturas distribuidas (microservicios, contenedores, autoescalado).",
                "flexibilidad": "Elige soluciones modulares o low-code para iterar rápido y personalizar."
            }
        }
    }
}


# ---------------------------
# INTERFAZ GRÁFICA
# ---------------------------
class ExpertSystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Experto")
        self.root.geometry("900x700")
        self.root.configure(bg="#f5f6fa")
        
        self.current_node = None
        self.trace = []
        
        self.setup_ui()
        self.show_welcome()
        self.enable_input()

    
    # ---------------------------
    # CONTROL DE ENTRADA
    # ---------------------------
    def disable_input(self):
        self.entry.config(state=tk.DISABLED)

    def enable_input(self):
        self.entry.config(state=tk.NORMAL)

    # ---------------------------
    # CONFIGURACIÓN UI
    # ---------------------------
    def setup_ui(self):
        header = tk.Frame(self.root, bg="#2c3e50", height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="Sistema Experto de Consulta",
            font=("Arial", 20, "bold"),
            fg="white",
            bg="#2c3e50"
        ).pack(pady=20)
        
        container = tk.Frame(self.root, bg="#f5f6fa")
        container.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)
        
        # Conversación
        conv_frame = tk.Frame(container, bg="white", relief=tk.SOLID, bd=1)
        conv_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self.conversation_text = scrolledtext.ScrolledText(
            conv_frame,
            wrap=tk.WORD,
            font=("Arial", 11),
            bg="white",
            fg="#2c3e50",
            padx=15,
            pady=15,
            state=tk.DISABLED,
            relief=tk.FLAT
        )
        self.conversation_text.pack(fill=tk.BOTH, expand=True)
        
        # Tags
        self.conversation_text.tag_config("ia", foreground="#16a085", font=("Arial", 11, "bold"))
        self.conversation_text.tag_config("user", foreground="#3498db", font=("Arial", 11, "bold"))
        self.conversation_text.tag_config("conclusion", foreground="#e74c3c", font=("Arial", 12, "bold"))
        
        # Zona de botones dinámicos
        self.options_frame = tk.Frame(container, bg="#f5f6fa")
        self.options_frame.pack(fill=tk.X, pady=(0, 15))

        # -------------------------
        # BOTONES FIJOS
        # -------------------------
        control_frame = tk.Frame(container, bg="#f5f6fa")
        control_frame.pack(fill=tk.X)

        tk.Button(
            control_frame,
            text="💾 Guardar Árbol",
            command=self.save_tree,
            bg="#27ae60",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            control_frame,
            text="🔄 Nueva Consulta",
            command=self.reset,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(0, 10))

        tk.Button(
            control_frame,
            text="📋 Ver Historial",
            command=self.show_trace,
            bg="#9b59b6",
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.LEFT)

        # Entrada
        input_frame = tk.Frame(container, bg="white", relief=tk.SOLID, bd=1)
        input_frame.pack(fill=tk.X, pady=(15, 0))
        
        self.entry = tk.Entry(
            input_frame,
            font=("Arial", 12),
            bg="white",
            fg="#2c3e50",
            relief=tk.FLAT
        )
        self.entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.entry.bind("<Return>", lambda e: self.send_message())
        
        tk.Button(
            input_frame,
            text="Enviar",
            command=self.send_message,
            bg="#3498db",
            fg="white",
            font=("Arial", 11, "bold"),
            relief=tk.FLAT,
            padx=20,
            cursor="hand2"
        ).pack(side=tk.RIGHT, padx=5, pady=5)
    
    # ---------------------------
    # MENSAJERÍA
    # ---------------------------
    def add_message(self, sender, text, tag=None):
        self.conversation_text.config(state=tk.NORMAL)
        
        if sender == "IA":
            self.conversation_text.insert(tk.END, "🤖 Asistente: ", "ia")
        else:
            self.conversation_text.insert(tk.END, "👤 Tú: ", "user")
        
        if tag:
            self.conversation_text.insert(tk.END, text + "\n\n", tag)
        else:
            self.conversation_text.insert(tk.END, text + "\n\n")
        
        self.conversation_text.config(state=tk.DISABLED)
        self.conversation_text.see(tk.END)
    
    def show_welcome(self):
        welcome = ("¡Bienvenido!\n\n"
                   "Puedo ayudarte en:\n"
                   "• Diagnóstico de síntomas\n"
                   "• Evaluación de riesgos\n"
                   "• Soluciones tecnológicas\n\n"
                   "Escribe tu consulta abajo...")
        self.add_message("IA", welcome)
    
    # ---------------------------
    # BOTONES DINÁMICOS
    # ---------------------------
    def clear_options(self):
        for widget in self.options_frame.winfo_children():
            widget.destroy()
    
    def show_options(self, options_list):
        self.clear_options()
        self.disable_input()  # 🔒 Bloquear entrada

        for option in options_list:
            btn = tk.Button(
                self.options_frame,
                text=option.upper(),
                command=lambda opt=option: self.select_option(opt),
                bg="#ecf0f1",
                fg="#2c3e50",
                font=("Arial", 10, "bold"),
                relief=tk.FLAT,
                padx=20,
                pady=12,
                cursor="hand2",
                activebackground="#3498db",
                activeforeground="white"
            )
            btn.pack(side=tk.LEFT, padx=5, pady=5)
    
    def select_option(self, option):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, option)
        self.enable_input()  # permitir envío
        self.send_message()
    
    # ---------------------------
    # PROCESAMIENTO DEL ÁRBOL
    # ---------------------------
    def find_best_branch(self, user_query):
        tokens = tokenize(user_query)
        best_key = None
        best_score = -1.0
        
        for opt_key, node in knowledge_tree["opciones"].items():
            keywords = node.get("keywords", [])
            score = keyword_score(tokens, keywords)
            if opt_key in tokens:
                score = max(score, 1.0)
            if score > best_score:
                best_score = score
                best_key = opt_key
        
        return best_key, best_score
    
    def process_node(self, node):
        if isinstance(node, str):
            self.trace.append(("conclusión", node, "hoja"))
            self.add_message("IA", "✅ CONCLUSIÓN:\n\n" + node, "conclusion")
            self.clear_options()
            self.enable_input()
            self.current_node = None
            return
        
        pregunta = node.get("pregunta", "")
        opciones = node.get("opciones", {})
        
        self.add_message("IA", pregunta)
        
        if opciones and len(opciones) <= 6:
            self.show_options(list(opciones.keys()))
        else:
            self.enable_input()
        
        self.current_node = node
    
    # ---------------------------
    # ENVÍO
    # ---------------------------
    def send_message(self):
        text = self.entry.get().strip()
        if not text:
            return

        self.entry.delete(0, tk.END)
        self.add_message("Tú", text)
        
        tokens = tokenize(text)
        
        # Primera pregunta
        if self.current_node is None:
            best_key, score = self.find_best_branch(text)
            
            if best_key and score >= 0.5:
                self.trace.append(("área detectada", best_key, f"confianza {score:.0%}"))
                self.process_node(knowledge_tree["opciones"][best_key])
            else:
                self.process_node(knowledge_tree)
            return
        
        # Procesar respuesta
        opciones = self.current_node.get("opciones", {})
        respuesta = text.lower()
        
        if respuesta not in opciones:
            matches = get_close_matches(respuesta, list(opciones.keys()), n=1, cutoff=0.6)
            if matches:
                respuesta = matches[0]
            elif respuesta in {"si", "s"} and "sí" in opciones:
                respuesta = "sí"
            elif respuesta in {"no", "n"} and "no" in opciones:
                respuesta = "no"
            else:
                self.add_message("IA", "❌ No entendí. Usa las opciones disponibles.")
                return
        
        pregunta = self.current_node.get("pregunta", "")
        self.trace.append((pregunta, respuesta, "ok"))
        
        next_node = opciones[respuesta]
        self.process_node(next_node)
    
    # ---------------------------
    # FUNCIONES EXTRAS
    # ---------------------------
    def reset(self):
        self.conversation_text.config(state=tk.NORMAL)
        self.conversation_text.delete(1.0, tk.END)
        self.conversation_text.config(state=tk.DISABLED)
        
        self.current_node = None
        self.trace = []
        self.clear_options()
        self.show_welcome()
        self.enable_input()
        self.entry.focus()
    
    def show_trace(self):
        if not self.trace:
            messagebox.showinfo("Historial", "No hay historial disponible aún.")
            return
        
        win = tk.Toplevel(self.root)
        win.title("Historial de Decisiones")
        win.geometry("650x450")
        win.configure(bg="#f5f6fa")
        
        tk.Label(
            win,
            text="Historial de Decisiones",
            font=("Arial", 16, "bold"),
            bg="#34495e",
            fg="white",
            pady=15
        ).pack(fill=tk.X)
        
        text = scrolledtext.ScrolledText(
            win,
            wrap=tk.WORD,
            font=("Courier", 10),
            bg="white",
            padx=15,
            pady=15
        )
        text.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        for i, (p1, p2, p3) in enumerate(self.trace, 1):
            text.insert(tk.END, f"[{i}] {p1}\n    → {p2} ({p3})\n\n")
        
        text.config(state=tk.DISABLED)

    def save_tree(self):
        with open("knowledge_tree_guardado.json", "w", encoding="utf-8") as f:
            json.dump(knowledge_tree, f, indent=4, ensure_ascii=False)
        messagebox.showinfo("Guardar Árbol", "Árbol de conocimiento guardado correctamente.")


# ---------------------------
# MAIN
# ---------------------------
def main():
    root = tk.Tk()
    app = ExpertSystemGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
