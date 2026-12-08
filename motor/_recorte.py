"""Recorte de fundo com rembg (roda no Python do rea-venv, onde o rembg está instalado). Chamado por motor/imagem.py.

    <python do rea-venv> motor/_recorte.py <entrada> <saida.png> <modelo> [--aparar]

Modelos ficam em .programas/u2net/models/<modelo>/<modelo>.onnx (cada um na sua pasta).
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    entrada, saida, modelo = a[0], a[1], a[2]
    os.environ["U2NET_HOME"] = os.path.join(RAIZ, ".programas", "u2net", "models", modelo)
    from PIL import Image
    from rembg import new_session, remove
    im = Image.open(entrada)
    im.load()
    r = remove(im.convert("RGB"), session=new_session(modelo))
    if "--aparar" in sys.argv:
        caixa = r.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        if caixa:
            r = r.crop(caixa)
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    r.save(saida)
    print(f"recorte: {saida} ({r.width}x{r.height}, {modelo})")


if __name__ == "__main__":
    main()
