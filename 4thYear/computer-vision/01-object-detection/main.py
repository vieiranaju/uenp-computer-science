import cv2
import matplotlib.pyplot as plt

#carregando a imagem
imagem = cv2.imread("foto4.jpeg")

#convertendo a imagem para escala de cinza
cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)

#carregando o classificador pre-treinado
classificador = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

#detectar os rostos
rostos = classificador.detectMultiScale(cinza, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

#imprimir quantos rostos foram encontrados
print(f"Encontrei {len(rostos)} rostos!")

#desenha os retangulos
for(x,y, largura, altura ) in rostos:
  cv2.rectangle(imagem, (x , y), (x + largura, y + altura), (0, 255, 0), 3);

  regiao_cinza = cinza[y:y+altura, x:x+largura]
  regiao_colorida = imagem[y:y+altura, x:x+largura]

texto = f"total de rostos: {len(rostos)}"
cv2.putText(imagem, texto, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

#exibindo o resultado
imagem_rgb = cv2.cvtColor(imagem, cv2.COLOR_BGR2RGB)
plt.imshow(imagem_rgb)
plt.axis("off") # Correção: alterado de plt.exists para plt.axis
plt.show()

cv2.imwrite("resultado_deteccao.jpg", imagem) # Corrigido: adicionado o argumento 'imagem' e alterado a extensão para .jpg

classificador_olhos = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")

total_olhos = 0

for(x,y, largura, altura ) in rostos:
  cv2.rectangle(imagem, (x, y), (x + largura, y + altura), (255, 0, 0), 2)

  regiao_cinza = cinza[y:y+altura, x:x+largura]
  regiao_colorida = imagem[y:y+altura, x:x+largura]

  olhos = classificador_olhos.detectMultiScale(regiao_cinza)
  total_olhos += len(olhos)

  for (ox, oy, ol, oa) in olhos:
    cv2.rectangle(regiao_colorida, (ox, oy), (ox + ol, oy + oa), (0, 0, 255), 2)

#imprimir quantos olhos foram encontrados
print(f"Encontrei {total_olhos} olhos!")

#atualizar texto na imagem com rostos e olhos
texto = f"Rostos: {len(rostos)}  |  Olhos: {total_olhos}"
cv2.putText(imagem, texto, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

#exibindo o resultado final
imagem_rgb = cv2.cvtColor(imagem, cv2.COLOR_BGR2RGB)
plt.imshow(imagem_rgb)
plt.axis("off")
plt.show()

cv2.imwrite("resultado_deteccao_final.jpg", imagem)
