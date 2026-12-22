# varlik/insan.bin ve araba.bin -> oyunun yüklediği insan.js ve araba.js (base64)
import base64, os
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'varlik')
for n in ('insan', 'araba'):
    b = base64.b64encode(open(f'{V}/{n}.bin', 'rb').read()).decode()
    with open(f'{V}/{n}.js', 'w') as f:
        f.write(f'// {n} modelleri (base64); blender/ klasöründeki betiklerle üretildi\n(window.VARLIK = window.VARLIK || {{}}).{n} = [\n')
        for i in range(0, len(b), 4000): f.write('"' + b[i:i + 4000] + '",\n')
        f.write('];\n')
