from pathlib import Path

import cv2
import numpy as np


# Caminhos dos arquivos.
pasta = Path(__file__).resolve().parent
entrada = pasta / "objetos_atividade.png"
saida = pasta / "resultado_moedas.png"

# Abre a imagem.
imagem = cv2.imdecode(np.fromfile(entrada, dtype=np.uint8), cv2.IMREAD_COLOR)
if imagem is None:
    raise ValueError("Não foi possível abrir objetos_atividade.png.")

# 1. Binariza com Otsu.
cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
_, binaria = cv2.threshold(cinza, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

# 2. Remove pequenos ruídos.
kernel = np.ones((3, 3), dtype=np.uint8)
limpa = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, kernel, iterations=2)

# Expande a área dos objetos.
area_objetos = cv2.dilate(limpa, kernel, iterations=3)

# Calcula a distância até as bordas.
distancia = cv2.distanceTransform(limpa, cv2.DIST_L2, 5)

# Seleciona os centros das moedas e exclui o arroz.
_, centros = cv2.threshold(distancia, 0.6 * distancia.max(), 255, cv2.THRESH_BINARY)
centros = np.uint8(centros)

# Marca a área ainda indefinida.
indefinida = cv2.subtract(area_objetos, centros)

# Rotula os centros; o fundo recebe 1.
_, marcadores = cv2.connectedComponents(centros)
marcadores = marcadores + 1
marcadores[indefinida == 255] = 0

# 3. Separa as moedas com watershed.
marcadores = cv2.watershed(imagem, marcadores)
resultado = imagem.copy()
total = 0

# 4. Contorna e numera as moedas.
for rotulo in np.unique(marcadores):
    if rotulo <= 1:
        continue

    mascara = np.uint8(marcadores == rotulo) * 255
    contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contornos:
        continue

    contorno = max(contornos, key=cv2.contourArea)
    M = cv2.moments(contorno)
    if M["m00"] == 0:
        continue

    # Calcula o centro da moeda.
    cx = int(M["m10"] / M["m00"])
    cy = int(M["m01"] / M["m00"])
    total += 1

    cv2.drawContours(resultado, [contorno], -1, (0, 255, 0), 2)
    cv2.putText(resultado, str(total), (cx - 10, cy + 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

# 5. Mostra o total.
print(f"Total de moedas: {total}")
cv2.putText(resultado, f"Total de moedas: {total}", (15, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

# Salva a imagem final.
sucesso, arquivo = cv2.imencode(".png", resultado)
if not sucesso:
    raise ValueError("Não foi possível gerar a imagem do resultado.")
arquivo.tofile(saida)
print(f"Resultado salvo em: {saida}")
