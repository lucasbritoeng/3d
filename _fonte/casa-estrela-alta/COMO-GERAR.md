# Casa Estrela Alta: app 3D (cliente e obra)

**Link:** https://lucasbritoeng.github.io/3d/casa-estrela-alta/

## O que tem
- **Início:** capa renderizada, com quatro caminhos.
- **Ambientes 360°:** 23 pontos (fachada, garagem, piscina, varandas, cômodos dos dois andares). Setas levam ao cômodo vizinho; planta pequena mostra a posição.
- **Passeio:** automático em 17 paradas, com escada. Tocar no piso anda até o ponto; há direcional na tela.
- **Maquete:** casa inteira, 1º andar ou térreo, com etiquetas de área.
- **Medidas:** planta cotada (lote, térreo, 1º andar), régua com encaixe nos cantos, peças, cortes e níveis, tabela de portas e janelas.
- Links diretos: `#ambientes/suite4`, `#passeio`, `#3d`, `#medidas/planta`, `#medidas/regua`, `#medidas/corte`, `#medidas/esq`.

## Coordenadas
Origem no canto frontal esquerdo do lote, x para a direita, y para o fundo, z = 0 no piso acabado do térreo. O modelo do Revit é girado 27°.

## Etapas (Python 3.13, bpy 5.3, ifcopenshell, three 0.170, esbuild)
Os scripts usam a pasta de trabalho /tmp/jf e o IFC em /mnt/user-data/uploads.
1. `ext2.py`, `names.py`, `prep.py`, `areas.py`: extraem o IFC, materiais e giram para o eixo do lote.
2. `textures.py`, `geo.py`: texturas e troca de materiais (moldura escura, ripado, pedra).
3. `charts.py`, `bake.py 22 1,2,3,0,-1`, `bakeg.py`, `dn2.py 0 1 2 3`, `vcs.py`: mapa de luz (cerca de 40 min).
4. `rooms.py`, `nav.py`, `export.py`: ambientes, esquadrias, caminhos e modelo para a web.
5. `env.py`, `envw.py`, `panos.py`, `hero.py`, `post.py`, `capas.py`, `assemble.py`: panoramas e capas (cerca de 2 h, um processo por imagem por causa da memória).
6. `page.sh`: compila `src/` e monta o `index.html`.

## O que não veio do IFC
Luminárias embutidas, ripado e pedra das fachadas (seguem as elevações da prancha), cerca viva, entorno e árvores são ilustração. Os lavatórios dos banhos das suítes 2 e 3 estão no nível do piso no IFC; foram subidos 80 cm só na visualização (`bakeg2.py` e `bakeg3.py` refazem a luz atrás deles). Medidas e áreas vêm do modelo e da prancha de 18/12/2026.

## Ao atualizar o projeto
Exporte o IFC de novo e refaça as etapas 1 a 6. Se paredes ou portas mudarem, revise `views.json` (câmeras), os links em `src/data.js` e o desenho da piscina, da grama e das luminárias em `geo.py`, `rs.py` e `src/core.js`.
