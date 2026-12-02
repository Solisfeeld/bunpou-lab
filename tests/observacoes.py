"""Regressão das observações no cartão de prática. Execute com python tests/observacoes.py."""
import os
from pathlib import Path

from playwright.sync_api import sync_playwright


def abrir_questao(page, id_questao):
    page.evaluate("""id => {
        const ex = EX.find(x => x.id === id);
        const item = {stage: -1, ex, gid: primaryGids(ex)[0]};
        startRun({mode: 'mista', items: [item]}, 'Revisão mista');
    }""", id_questao)


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv('BROWSER_PATH'))
    page = browser.new_page()
    page.route('https://**/*', lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
    cartao = page.locator('.qcard')
    notas = cartao.locator('.qprompt .qnote')

    for id_questao, dica in [
        ('x149', 'Parece prática, pela aparência.'),
        ('x178', 'É melhor voltar logo.'),
        ('x584', 'Primeiro o filme; depois, o jantar.'),
        ('x159', 'As duas ações ao mesmo tempo, pela mesma pessoa.'),
        ('x479', 'As duas ações ao mesmo tempo.'),
        ('x105', 'Só depois de terminar a leitura é que dormiu.'),
    ]:
        abrir_questao(page, id_questao)
        frase = dica.casefold().rstrip('.')
        assert frase not in cartao.inner_text().casefold(), id_questao
        cartao.get_by_role('button', name='Não sei', exact=True).click()
        # A dica não volta ao enunciado depois da resposta; o feedback continua.
        assert notas.count() == 0, id_questao
        assert cartao.locator('.fb .fl-tr').count() == 1, id_questao

    abrir_questao(page, 'x100')
    assert notas.inner_text() == 'Contexto de trabalho, registro formal e escrito.'
    abrir_questao(page, 'x192')
    assert notas.inner_text() == 'Apontando um prédio distante.'
    abrir_questao(page, 'x426')
    contexto = cartao.locator('.qctx')
    assert contexto.is_visible()
    assert contexto.locator('.qctx-pt').count() == 0
    cartao.get_by_role('button', name='Não sei', exact=True).click()
    assert contexto.locator('.qctx-pt').is_visible()
    # Contexto original que precisa aparecer antes da resposta.
    for id_questao, contexto in [
        ('x18', 'Escolha o par correto.'),
        ('x417', 'Registro formal.'),
        ('x109', 'Registro neutro.'),
        ('x472', 'Contexto: você reservou um quarto achando que seria espaçoso. Ao chegar, viu que a realidade era outra.'),
    ]:
        abrir_questao(page, id_questao)
        assert notas.all_inner_texts() == [contexto], (id_questao, notas.all_inner_texts())
    # Apoio que entrega a resposta não aparece no enunciado.
    for id_questao in ['x474', 'x93', 'x340']:
        abrir_questao(page, id_questao)
        assert notas.count() == 0, id_questao
    # Rótulo de classe gramatical não aparece na glossa antes da resposta.
    abrir_questao(page, 'x136')
    assert 'NA-adjetivo' not in cartao.inner_text()
    assert 'ゆうめい = famoso' in cartao.locator('.qvocab').inner_text().replace('\n', '')
    abrir_questao(page, 'x305')
    assert 'É melhor voltar logo.' in cartao.locator('.qprompt').inner_text()
    browser.close()
