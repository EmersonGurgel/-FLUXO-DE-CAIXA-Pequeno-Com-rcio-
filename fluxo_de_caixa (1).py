"""
╔══════════════════════════════════════════════════════╗
║         FLUXO DE CAIXA — Pequeno Comércio            ║
║  Software simples para controle de entradas/saídas   ║
║  Arquivo único — basta rodar com Python 3            ║
╚══════════════════════════════════════════════════════╝

Dependências: apenas bibliotecas padrão do Python 3
  - tkinter  (interface gráfica)
  - csv      (persistência de dados)
  - datetime (data e hora dos registros)
  - os       (verificar existência do arquivo de dados)
"""

import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime

# ─────────────────────────────────────────────
#  CONFIGURAÇÕES GERAIS
# ─────────────────────────────────────────────

ARQUIVO_DADOS = "fluxo_caixa.csv"   # Salvo na mesma pasta do script

# Paleta de cores — tons neutros e pastéis, visual limpo
CORES = {
    "fundo":           "#F5F5F0",   # Branco levemente quente (fundo geral)
    "painel_saldo":    "#2D2D2D",   # Painel escuro para o saldo se destacar
    "texto_saldo":     "#FFFFFF",   # Texto branco sobre painel escuro
    "saldo_positivo":  "#6FCF97",   # Verde suave para saldo positivo
    "saldo_negativo":  "#EB5757",   # Vermelho suave para saldo negativo
    "saldo_zero":      "#BDBDBD",   # Cinza para saldo zero
    "entrada_btn":     "#4CAF7D",   # Verde para botão de entrada
    "entrada_hover":   "#3D9B6B",   # Verde escuro (hover)
    "saida_btn":       "#E07B54",   # Laranja-terracota para botão de saída
    "saida_hover":     "#C96A43",   # Laranja escuro (hover)
    "formulario":      "#FFFFFF",   # Fundo do formulário
    "borda":           "#E0E0DA",   # Bordas sutis
    "texto_principal": "#2D2D2D",   # Texto escuro principal
    "texto_secundario":"#757575",   # Texto cinza (rótulos)
    "linha_entrada":   "#EBF7F1",   # Fundo linha de entrada na tabela
    "linha_saida":     "#FDF0EB",   # Fundo linha de saída na tabela
    "cabecalho_tabela":"#EFEFEA",   # Cabeçalho da tabela
}

FONTE_TITULO    = ("Georgia", 13, "bold")
FONTE_SALDO     = ("Georgia", 36, "bold")
FONTE_LABEL_SALDO = ("Georgia", 11)
FONTE_ROTULO    = ("Helvetica", 10)
FONTE_ENTRADA   = ("Helvetica", 13)
FONTE_BOTAO     = ("Helvetica", 12, "bold")
FONTE_TABELA    = ("Helvetica", 10)
FONTE_CABECALHO = ("Helvetica", 10, "bold")
FONTE_RODAPE    = ("Helvetica", 9)


# ─────────────────────────────────────────────
#  FUNÇÕES DE DADOS (CSV)
# ─────────────────────────────────────────────

def carregar_dados():
    """Lê o CSV e retorna uma lista de dicionários com as movimentações."""
    movimentacoes = []
    if not os.path.exists(ARQUIVO_DADOS):
        return movimentacoes

    with open(ARQUIVO_DADOS, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linha in reader:
            movimentacoes.append(linha)

    return movimentacoes


def salvar_movimentacao(tipo, descricao, valor):
    """Acrescenta uma nova linha no CSV (cria o arquivo se não existir)."""
    arquivo_novo = not os.path.exists(ARQUIVO_DADOS)
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")

    with open(ARQUIVO_DADOS, "a", newline="", encoding="utf-8") as f:
        campos = ["data", "tipo", "descricao", "valor"]
        writer = csv.DictWriter(f, fieldnames=campos)

        if arquivo_novo:
            writer.writeheader()   # Escreve o cabeçalho apenas na primeira vez

        writer.writerow({
            "data":      agora,
            "tipo":      tipo,
            "descricao": descricao,
            "valor":     f"{valor:.2f}",
        })


def calcular_saldo(movimentacoes):
    """Soma entradas e subtrai saídas para devolver o saldo atual."""
    saldo = 0.0
    for mov in movimentacoes:
        try:
            v = float(mov["valor"])
        except ValueError:
            continue
        if mov["tipo"] == "Entrada":
            saldo += v
        else:
            saldo -= v
    return saldo


# ─────────────────────────────────────────────
#  CLASSE PRINCIPAL — INTERFACE GRÁFICA
# ─────────────────────────────────────────────

class FluxoCaixaApp:
    def __init__(self, root):
        self.root = root
        self._configurar_janela()
        self._construir_interface()
        self._carregar_historico_inicial()

    # ── Configuração da janela principal ─────
    def _configurar_janela(self):
        self.root.title("Fluxo de Caixa")
        self.root.configure(bg=CORES["fundo"])
        self.root.resizable(False, False)

        # Centraliza a janela na tela
        largura, altura = 680, 720
        x = (self.root.winfo_screenwidth()  - largura) // 2
        y = (self.root.winfo_screenheight() - altura)  // 2
        self.root.geometry(f"{largura}x{altura}+{x}+{y}")

    # ── Montagem dos blocos da interface ─────
    def _construir_interface(self):
        # 1) Painel superior — Saldo
        self._criar_painel_saldo()
        # 2) Formulário de registro
        self._criar_formulario()
        # 3) Tabela de histórico
        self._criar_tabela_historico()
        # 4) Rodapé informativo
        self._criar_rodape()

    # ── 1. PAINEL DE SALDO ────────────────────
    def _criar_painel_saldo(self):
        painel = tk.Frame(self.root, bg=CORES["painel_saldo"], pady=22)
        painel.pack(fill="x")

        tk.Label(
            painel,
            text="SALDO ATUAL",
            font=FONTE_LABEL_SALDO,
            bg=CORES["painel_saldo"],
            fg="#AAAAAA",
        ).pack()

        # Variável que atualiza o saldo em tempo real
        self.var_saldo = tk.StringVar(value="R$ 0,00")
        self.lbl_saldo = tk.Label(
            painel,
            textvariable=self.var_saldo,
            font=FONTE_SALDO,
            bg=CORES["painel_saldo"],
            fg=CORES["saldo_zero"],
        )
        self.lbl_saldo.pack()

        # Data/hora atual
        self.var_data = tk.StringVar()
        self._atualizar_relogio()
        tk.Label(
            painel,
            textvariable=self.var_data,
            font=FONTE_RODAPE,
            bg=CORES["painel_saldo"],
            fg="#888888",
        ).pack(pady=(4, 0))

    def _atualizar_relogio(self):
        """Atualiza o relógio no painel a cada segundo."""
        agora = datetime.now().strftime("%A, %d de %B de %Y  •  %H:%M:%S")
        # Tradução simples dos dias/meses mais comuns
        traducoes = {
            "Monday": "Segunda-feira", "Tuesday": "Terça-feira",
            "Wednesday": "Quarta-feira", "Thursday": "Quinta-feira",
            "Friday": "Sexta-feira", "Saturday": "Sábado", "Sunday": "Domingo",
            "January": "Janeiro", "February": "Fevereiro", "March": "Março",
            "April": "Abril", "May": "Maio", "June": "Junho",
            "July": "Julho", "August": "Agosto", "September": "Setembro",
            "October": "Outubro", "November": "Novembro", "December": "Dezembro",
        }
        for en, pt in traducoes.items():
            agora = agora.replace(en, pt)
        self.var_data.set(agora)
        self.root.after(1000, self._atualizar_relogio)

    # ── 2. FORMULÁRIO DE REGISTRO ─────────────
    def _criar_formulario(self):
        frame = tk.Frame(
            self.root, bg=CORES["formulario"],
            padx=28, pady=20,
            highlightbackground=CORES["borda"],
            highlightthickness=1,
        )
        frame.pack(fill="x", padx=18, pady=(16, 0))

        tk.Label(
            frame, text="Novo Registro",
            font=FONTE_TITULO,
            bg=CORES["formulario"],
            fg=CORES["texto_principal"],
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 14))

        # ── Rótulo + campo Descrição ──
        tk.Label(
            frame, text="Descrição / Produto",
            font=FONTE_ROTULO,
            bg=CORES["formulario"],
            fg=CORES["texto_secundario"],
        ).grid(row=1, column=0, sticky="w")

        self.var_descricao = tk.StringVar()
        campo_desc = tk.Entry(
            frame,
            textvariable=self.var_descricao,
            font=FONTE_ENTRADA,
            width=26,
            relief="solid",
            bd=1,
            highlightthickness=2,
            highlightcolor=CORES["entrada_btn"],
            highlightbackground=CORES["borda"],
        )
        campo_desc.grid(row=2, column=0, columnspan=2, sticky="ew", padx=(0, 12), ipady=6)

        # ── Rótulo + campo Valor ──
        tk.Label(
            frame, text="Valor (R$)",
            font=FONTE_ROTULO,
            bg=CORES["formulario"],
            fg=CORES["texto_secundario"],
        ).grid(row=1, column=2, sticky="w")

        self.var_valor = tk.StringVar()
        campo_valor = tk.Entry(
            frame,
            textvariable=self.var_valor,
            font=FONTE_ENTRADA,
            width=12,
            relief="solid",
            bd=1,
            highlightthickness=2,
            highlightcolor=CORES["entrada_btn"],
            highlightbackground=CORES["borda"],
        )
        campo_valor.grid(row=2, column=2, sticky="ew", ipady=6)

        # Permite pressionar Enter para focar no próximo campo
        campo_desc.bind("<Return>", lambda e: campo_valor.focus_set())
        campo_valor.bind("<Return>", lambda e: self._registrar("Entrada"))

        frame.columnconfigure(1, weight=1)

        # ── Botões de ação ──
        frame_botoes = tk.Frame(frame, bg=CORES["formulario"])
        frame_botoes.grid(row=3, column=0, columnspan=4, pady=(16, 0), sticky="ew")

        self.btn_entrada = tk.Button(
            frame_botoes,
            text="✚  Registrar Entrada",
            font=FONTE_BOTAO,
            bg=CORES["entrada_btn"],
            fg="white",
            activebackground=CORES["entrada_hover"],
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=18, pady=11,
            command=lambda: self._registrar("Entrada"),
        )
        self.btn_entrada.pack(side="left", expand=True, fill="x", padx=(0, 8))

        self.btn_saida = tk.Button(
            frame_botoes,
            text="✖  Registrar Saída",
            font=FONTE_BOTAO,
            bg=CORES["saida_btn"],
            fg="white",
            activebackground=CORES["saida_hover"],
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=18, pady=11,
            command=lambda: self._registrar("Saída"),
        )
        self.btn_saida.pack(side="left", expand=True, fill="x")

        # Efeito hover nos botões
        self._bind_hover(self.btn_entrada, CORES["entrada_btn"], CORES["entrada_hover"])
        self._bind_hover(self.btn_saida,   CORES["saida_btn"],   CORES["saida_hover"])

    @staticmethod
    def _bind_hover(btn, cor_normal, cor_hover):
        btn.bind("<Enter>", lambda e: btn.config(bg=cor_hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=cor_normal))

    # ── 3. TABELA DE HISTÓRICO ────────────────
    def _criar_tabela_historico(self):
        frame = tk.Frame(self.root, bg=CORES["fundo"])
        frame.pack(fill="both", expand=True, padx=18, pady=(14, 0))

        # Cabeçalho da seção
        cabecalho = tk.Frame(frame, bg=CORES["fundo"])
        cabecalho.pack(fill="x")

        tk.Label(
            cabecalho,
            text="Histórico de Movimentações",
            font=FONTE_TITULO,
            bg=CORES["fundo"],
            fg=CORES["texto_principal"],
        ).pack(side="left")

        self.lbl_total = tk.Label(
            cabecalho,
            text="0 registros",
            font=FONTE_RODAPE,
            bg=CORES["fundo"],
            fg=CORES["texto_secundario"],
        )
        self.lbl_total.pack(side="right", pady=4)

        # Estilo da Treeview (tabela)
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure(
            "Caixa.Treeview",
            background=CORES["formulario"],
            fieldbackground=CORES["formulario"],
            foreground=CORES["texto_principal"],
            font=FONTE_TABELA,
            rowheight=30,
            borderwidth=0,
        )
        estilo.configure(
            "Caixa.Treeview.Heading",
            background=CORES["cabecalho_tabela"],
            foreground=CORES["texto_secundario"],
            font=FONTE_CABECALHO,
            relief="flat",
        )
        estilo.map("Caixa.Treeview", background=[("selected", "#D6EAF8")])

        # Treeview com colunas
        colunas = ("data", "tipo", "descricao", "valor")
        self.tabela = ttk.Treeview(
            frame,
            columns=colunas,
            show="headings",
            style="Caixa.Treeview",
            selectmode="browse",
        )

        self.tabela.heading("data",      text="Data / Hora")
        self.tabela.heading("tipo",      text="Tipo")
        self.tabela.heading("descricao", text="Descrição")
        self.tabela.heading("valor",     text="Valor (R$)")

        self.tabela.column("data",      width=140, anchor="center")
        self.tabela.column("tipo",      width=80,  anchor="center")
        self.tabela.column("descricao", width=260, anchor="w")
        self.tabela.column("valor",     width=110, anchor="e")

        # Tags de cor por tipo
        self.tabela.tag_configure("entrada", background=CORES["linha_entrada"])
        self.tabela.tag_configure("saida",   background=CORES["linha_saida"])

        # Barra de rolagem
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=scroll.set)

        self.tabela.pack(side="left", fill="both", expand=True, pady=(8, 0))
        scroll.pack(side="right", fill="y", pady=(8, 0))

    # ── 4. RODAPÉ ─────────────────────────────
    def _criar_rodape(self):
        tk.Label(
            self.root,
            text=f"Dados salvos em: {os.path.abspath(ARQUIVO_DADOS)}",
            font=FONTE_RODAPE,
            bg=CORES["fundo"],
            fg=CORES["texto_secundario"],
        ).pack(pady=(6, 8))

    # ─────────────────────────────────────────────
    #  LÓGICA DE NEGÓCIO
    # ─────────────────────────────────────────────

    def _registrar(self, tipo):
        """Valida os campos, salva no CSV e atualiza a interface."""
        descricao = self.var_descricao.get().strip()
        valor_txt = self.var_valor.get().strip().replace(",", ".")

        # ── Validações simples e amigáveis ──
        if not descricao:
            messagebox.showwarning(
                "Campo vazio",
                "Por favor, preencha a Descrição antes de continuar.",
            )
            return

        if not valor_txt:
            messagebox.showwarning(
                "Campo vazio",
                "Por favor, informe o Valor (R$) antes de continuar.",
            )
            return

        try:
            valor = float(valor_txt)
            if valor <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Valor inválido",
                "Digite um valor numérico maior que zero.\nExemplo: 25,50 ou 100",
            )
            return

        # ── Salva no arquivo CSV ──
        salvar_movimentacao(tipo, descricao, valor)

        # ── Adiciona à tabela na interface ──
        agora = datetime.now().strftime("%d/%m/%Y %H:%M")
        tag = "entrada" if tipo == "Entrada" else "saida"
        sinal = "+" if tipo == "Entrada" else "−"
        self.tabela.insert(
            "", "end",
            values=(agora, tipo, descricao, f"{sinal} R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")),
            tags=(tag,),
        )

        # Rola até o último item inserido
        self.tabela.yview_moveto(1)

        # ── Atualiza saldo ──
        movs = carregar_dados()
        self._atualizar_saldo(calcular_saldo(movs))

        # ── Atualiza contador de registros ──
        total = len(self.tabela.get_children())
        self.lbl_total.config(text=f"{total} registro{'s' if total != 1 else ''}")

        # ── Limpa os campos ──
        self.var_descricao.set("")
        self.var_valor.set("")

    def _atualizar_saldo(self, saldo):
        """Atualiza o rótulo do saldo com cor adequada ao valor."""
        saldo_fmt = f"R$ {abs(saldo):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        if saldo < 0:
            saldo_fmt = "− " + saldo_fmt
            cor = CORES["saldo_negativo"]
        elif saldo > 0:
            cor = CORES["saldo_positivo"]
        else:
            cor = CORES["saldo_zero"]

        self.var_saldo.set(saldo_fmt)
        self.lbl_saldo.config(fg=cor)

    def _carregar_historico_inicial(self):
        """Popula a tabela com os dados já existentes no CSV ao abrir."""
        movimentacoes = carregar_dados()
        for mov in movimentacoes:
            tipo = mov.get("tipo", "")
            tag  = "entrada" if tipo == "Entrada" else "saida"
            sinal = "+" if tipo == "Entrada" else "−"
            try:
                v = float(mov.get("valor", 0))
                valor_fmt = f"{sinal} R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            except ValueError:
                valor_fmt = mov.get("valor", "")

            self.tabela.insert(
                "", "end",
                values=(mov.get("data", ""), tipo, mov.get("descricao", ""), valor_fmt),
                tags=(tag,),
            )

        # Atualiza saldo e contador
        self._atualizar_saldo(calcular_saldo(movimentacoes))
        total = len(movimentacoes)
        self.lbl_total.config(text=f"{total} registro{'s' if total != 1 else ''}")

        # Rola até o final da lista
        if total:
            self.tabela.yview_moveto(1)


# ─────────────────────────────────────────────
#  PONTO DE ENTRADA
# ─────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    app = FluxoCaixaApp(root)
    root.mainloop()
