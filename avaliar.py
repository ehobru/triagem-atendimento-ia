"""Mede o modelo e compara com a regra de palavras-chave.

Uso: python avaliar.py
"""
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from triagem.fluxo import confiavel
from triagem.modelo import carregar, criar_modelo, treinar
from triagem.regras import classificar_por_regra


def main():
    treino, teste = carregar("treino"), carregar("teste")
    x, y = treino["mensagem"], treino["categoria"]

    # Validação cruzada: cada mensagem é prevista por um modelo que não a viu.
    dobras = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    probs = cross_val_predict(criar_modelo(), x, y, cv=dobras, method="predict_proba")
    classes = sorted(y.unique())
    previsto = [classes[i] for i in probs.argmax(axis=1)]

    print(f"Treino: {len(treino)} mensagens | Teste: {len(teste)} mensagens\n")
    print("VALIDAÇÃO CRUZADA (treino)")
    print(f"  Regra de palavras-chave: {accuracy_score(y, x.map(classificar_por_regra)):.1%}")
    print(f"  Modelo:                  {accuracy_score(y, previsto):.1%}\n")

    print("LIMITE DE CONFIANÇA (validação cruzada, sem a regra extra de fluxo.py)")
    print("  limite  automático  acerto no automático")
    confianca, certo = probs.max(axis=1), pd.Series(previsto) == y
    for limite in (0.0, 0.3, 0.4, 0.5, 0.6, 0.7):
        aceito = confianca >= limite
        if aceito.any():
            print(f"  {limite:.1f}     {aceito.mean():>6.1%}      {certo[aceito].mean():>6.1%}")

    def resumo(nome, mensagens, confiancas, acertos=None):
        aceito = pd.Series([confiavel(m, c) for m, c in zip(mensagens, confiancas)])
        texto = f"  {nome:<20} {aceito.sum():>3} de {len(aceito)} seguem sem revisão"
        if acertos is not None:
            texto += f", com {pd.Series(list(acertos))[aceito].mean():.1%} de acerto"
        print(texto)

    modelo = treinar()
    final = modelo.predict(teste["mensagem"])
    print("\nTESTE SEPARADO")
    print(f"  Regra de palavras-chave: "
          f"{accuracy_score(teste['categoria'], teste['mensagem'].map(classificar_por_regra)):.1%}")
    print(f"  Modelo:                  {accuracy_score(teste['categoria'], final):.1%}\n")
    print(classification_report(teste["categoria"], final, zero_division=0))
    print("Matriz de confusão (linha = correto, coluna = previsto)")
    print(pd.DataFrame(confusion_matrix(teste["categoria"], final, labels=classes),
                       index=classes, columns=[c[:9] for c in classes]).to_string())
    probs_teste = modelo.predict_proba(teste["mensagem"]).max(axis=1)
    fora = carregar("fora_do_escopo")["mensagem"]
    print("\nCOM O LIMITE USADO NO PROGRAMA")
    resumo("Validação cruzada:", x, confianca, certo)
    resumo("Teste separado:", teste["mensagem"], probs_teste, final == teste["categoria"])
    resumo("Fora do escopo:", fora, modelo.predict_proba(fora).max(axis=1))
    print("\nErros no teste:")
    for linha, prev, conf in zip(teste.itertuples(), final, probs_teste):
        if linha.categoria != prev:
            print(f"  [{conf:.2f}] {linha.mensagem} | correto: {linha.categoria} | previsto: {prev}")


if __name__ == "__main__":
    main()
