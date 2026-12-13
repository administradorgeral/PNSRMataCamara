"""Confrontar a vizinhança do CAVE e dois trechos de controle. Medidas em EPSG:31983."""
from functools import reduce
from operator import and_

import shapely as sh
from shapely.geometry import box

import alcance_matas as am
import faces_entorno as faces
import comparar_matas as m
import subzona_pda as pda


def medir(parque, ponto, estado, municipio, rios, segmento):
    for rel, sha in pda.HASHES.items():
        m.verificar(m.FONTES / rel, sha)
    subzona = pda.extrair(parque)[0]
    _, vias = faces.ler_faces(parque.buffer(2501, quad_segs=512))
    avenida = vias["AVENIDA", "TRES DE MAIO"]
    # A Emenda 51/2025 cita as vias, sem indicar os trechos. Distinguir
    # a face mais próxima do endereço daquela mais próxima do parque.
    referencias = {"mario_andrade": vias["ESTRADA","MARIO DE ANDRADE"],
                   "silveira_vieira": vias["RUA","SILVEIRA VIEIRA"]}
    def medir_via(linha):
        da_unidade = sh.get_point(sh.shortest_line(ponto, linha), -1)
        do_parque = sh.get_point(sh.shortest_line(parque, linha), -1)
        return dict(ate_endereco_m=round(ponto.distance(linha)),
                    ate_parque_m=round(parque.distance(linha)),
                    entre_faces_mais_proximas_m=round(da_unidade.distance(do_parque)),
                    da_face_proxima_ao_endereco_ate_parque_m=round(da_unidade.distance(parque)))
    # Mesmo parque fixo e mesmas 32 translações do ensaio de alcance.
    dois = parque.buffer(2000, quad_segs=512)
    quinhentos = parque.buffer(500, quad_segs=512)
    original = m.tocam_parque((estado & municipio) & dois, parque)
    redes = [original] + [g for _, g in am.deslocar(estado, municipio, parque, dois, m.tocam_parque)]
    consenso = reduce(and_, redes)
    trajeto = m.tocam_parque(consenso, parque)
    if len(redes) != 33 or m.area(trajeto - quinhentos) != 65.42:
        raise ValueError("Conferir a reprodução do ensaio de alcance")
    # Não confundir a parte que coincide em todas as repetições com a que
    # mantém uma rota fixa até o parque. Não preencher interrupções do traçado.
    janelas = {}
    for raio in (100, 250, 500):
        j = ponto.buffer(raio, quad_segs=128)
        if not dois.covers(j) or j.intersects(quinhentos):
            raise ValueError("Rever raio ou o endereço da APTA")
        alvo = j & original
        valores = [(j & g).area for g in redes]
        if not box(*am.JANELA).covers(alvo):
            raise ValueError("Falta cobertura Sentinel sobre a parcela medida")
        cena = am.conferir_cena(original, alvo, parque, m.tocam_parque)
        janelas[str(raio)] = dict(
            subzona_ha=m.area(subzona & j), ligada_na_subzona_ha=m.area(alvo & subzona),
            ligada_ha=m.area(alvo), drenagem_na_ligada_m=round((alvo & rios).length),
            com_area=sum(v > 0 for v in valores), menor_ha=round(min(valores)/10000, 2),
            maior_ha=round(max(valores)/10000, 2), mesma_area_ha=m.area(consenso & j),
            trajeto_fixo_m2=round((trajeto & j).area, 2), sentinel=cena)
    apta = dict(alinhamentos=len(redes), ate_face_tres_de_maio_m=round(ponto.distance(avenida)),
                vias_art279={k:medir_via(linha) for k,linha in referencias.items()},
                ate_subzona_m=round(ponto.distance(subzona)), janelas=janelas)
    # Supõem-se apenas distâncias planas. A base viária é de faces de quadras.
    a, b = [vias["ESTRADA", nome].buffer(25, quad_segs=32)
            for nome in ("CARMEM RIBEIRO SALVETTI", "DO ENGENHO")]
    encontro = (a & b & trajeto) - quinhentos
    if m.area(encontro) != 1.68:
        raise ValueError("Rever trecho compartilhado pelas estradas")
    def contexto(g):
        # Separar as duas interpretações de 2006. Sobreposições não recebem rótulo.
        zonas = {k:am.zoneamento(k, g, m.projetar)[1] for k in am.URBANO}
        return dict(area_ha=m.area(g), drenagem_m=round((g & rios).length), usos=zonas)
    entorno = segmento.buffer(100, quad_segs=128)
    oeste = contexto(entorno)
    oeste.update(ate_drenagem_m=round(segmento.distance(rios)),
                 ate_face_m=round(min(segmento.distance(g) for k,g in vias.items() if k[0] in faces.PRINCIPAL)))
    return (dict(apta=apta, oeste_100m=oeste, trecho_salvetti_engenho=contexto(encontro),
                 carta=pda.HASHES, faces=faces.HASHES),
            [m.feicao("tres_maio", avenida), m.feicao("subzona_apta", subzona.boundary)] +
            [m.feicao(k, linha) for k,linha in referencias.items()])
