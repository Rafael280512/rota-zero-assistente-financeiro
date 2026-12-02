#!/usr/bin/env python3
"""Confere os dados de um mapa de fluxo (skill mapa-de-fluxo).

Uso: python3 checar_fluxo.py caminho/do/mapa.html [outro.html ...]
Aceita também um .json só com os dados. Sai com código 1 se achar problema.
"""
import json
import re
import sys

TIPOS = {"gatilho", "decisao", "acao", "dado", "resposta", "erro", "fim", "nota"}
TERMINAIS = {"resposta", "erro", "fim", "nota"}
SEGREDO = re.compile(r"(sk-[A-Za-z0-9]{16,}|eyJ[A-Za-z0-9_-]{20,}\.|ghp_[A-Za-z0-9]{20,}|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b)")


def carregar(caminho):
    texto = open(caminho, encoding="utf-8").read()
    if caminho.endswith(".json"):
        return json.loads(texto), texto
    m = re.search(r'<script type="application/json" id="fluxo">(.*?)</script>', texto, re.S)
    if not m:
        raise ValueError('bloco <script type="application/json" id="fluxo"> não encontrado')
    return json.loads(m.group(1)), texto


def checar(dados, texto):
    erros = []
    nos = dados.get("nos") or []
    ligs = dados.get("ligacoes") or []
    if not dados.get("titulo"):
        erros.append("falta o campo titulo")
    if not nos:
        erros.append("nenhum nó em 'nos'")
    ids = [n.get("id") for n in nos]
    repetidos = {i for i in ids if ids.count(i) > 1}
    if repetidos:
        erros.append(f"ids repetidos: {sorted(repetidos)}")
    conj = set(ids)
    grupos = {g.get("id") for g in dados.get("grupos") or []}
    for n in nos:
        if n.get("tipo") not in TIPOS:
            erros.append(f"nó {n.get('id')}: tipo '{n.get('tipo')}' inválido (use {sorted(TIPOS)})")
        if not n.get("titulo"):
            erros.append(f"nó {n.get('id')}: sem titulo")
        if n.get("grupo") and n["grupo"] not in grupos:
            erros.append(f"nó {n.get('id')}: grupo '{n['grupo']}' não declarado em 'grupos'")
    saidas = {i: [] for i in conj}
    entradas = {i: 0 for i in conj}
    for l in ligs:
        if l.get("de") not in conj:
            erros.append(f"ligação de '{l.get('de')}' aponta de um nó inexistente")
            continue
        if l.get("para") not in conj:
            erros.append(f"ligação para '{l.get('para')}' aponta para um nó inexistente")
            continue
        saidas[l["de"]].append(l)
        entradas[l["para"]] += 1
    tipo = {n.get("id"): n.get("tipo") for n in nos}
    if nos and not any(t == "gatilho" for t in tipo.values()):
        erros.append("nenhum nó do tipo gatilho (o que dispara o fluxo)")
    for i in conj:
        t = tipo[i]
        if t == "decisao":
            if len(saidas[i]) < 2:
                erros.append(f"decisão '{i}' precisa de pelo menos duas saídas")
            elif not all(s.get("rotulo") for s in saidas[i]):
                erros.append(f"decisão '{i}' tem saída sem rotulo (ex.: sim/não)")
        elif t not in TERMINAIS and not saidas[i]:
            erros.append(f"nó '{i}' ({t}) não leva a lugar nenhum; termine em resposta, erro ou fim")
        if t not in ("gatilho", "nota") and entradas[i] == 0:
            erros.append(f"nó '{i}' ({t}) não recebe nenhuma seta")
    if SEGREDO.search(texto):
        erros.append("possível segredo ou CPF no arquivo; remova antes de salvar")
    return erros


def main(args):
    if not args:
        print(__doc__)
        return 2
    falhou = False
    for caminho in args:
        try:
            dados, texto = carregar(caminho)
            erros = checar(dados, texto)
        except Exception as e:  # arquivo ilegível ou JSON quebrado
            erros = [f"não consegui ler: {e}"]
        if erros:
            falhou = True
            print(f"FALHOU {caminho}")
            for e in erros:
                print(f"  - {e}")
        else:
            print(f"OK {caminho}: {len(dados.get('nos', []))} nós, {len(dados.get('ligacoes', []))} ligações")
    return 1 if falhou else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
