"""Single-page vector plates for inclusion by xdvipdfmx.

PDF type 5 shadings interpolate vertex colours on a curvilinear triangle
mesh. Coordinates are in the model's plane, with y increasing upwards.
Use the same NumPy-only writer on every platform, without font or date data.
"""

from zlib import compress

import numpy as np


def stream(data, attributes=''):
    data = compress(data, 9)
    return (
        f'<<{attributes} /Length {len(data)} /Filter /FlateDecode>>\nstream\n'.encode()
        + data
        + b'\nendstream'
    )


class Plate:
    def __init__(self, width, height):
        self.box = f'0 0 {width} {height}'
        self.commands = []
        self.shadings = []

    def mesh(self, x, y, rgb, transforms=None, clip=None):
        """Each pair of neighbouring rows forms one strip of triangles."""
        x, y = np.broadcast_arrays(x, y)
        rows, cols = x.shape
        colours = np.broadcast_to(rgb, (rows, cols, 3))
        if min(rows, cols) < 2 or not all(np.isfinite(a).all() for a in (x, y, colours)):
            raise ValueError('Invalid shading mesh')
        data = np.empty(x.shape, dtype=[('xy', '>u2', 2), ('rgb', 'u1', 3)])
        ranges = []
        for i, a in enumerate((x, y)):
            lo, hi = a.min(), a.max()
            if hi <= lo:
                raise ValueError('Degenerate shading mesh')
            ranges.append(f'{lo:.6f} {hi:.6f}')
            data['xy'][..., i] = np.rint((a - lo) / (hi - lo) * 65535)
        data['rgb'] = np.rint(np.clip(colours, 0, 255))
        self.shadings.append(
            stream(
                data.tobytes(),
                f'/ShadingType 5 /ColorSpace /DeviceRGB /VerticesPerRow {cols} '
                f'/BitsPerCoordinate 16 /BitsPerComponent 8 /Decode [{" ".join(ranges)} 0 1 0 1 0 1]',
            )
        )
        shade = f'/S{len(self.shadings)} sh'
        if clip:
            left, bottom, width, height = clip
            shade = f'q {left} {bottom} {width} {height} re W n {shade} Q'
        if transforms is None:
            self.commands.append(shade)
        else:
            # Lighten keeps the brighter channel in overlapping halos.
            # A pair of transforms reuses exactly the same spiral structure.
            for matrix in transforms:
                coords = ' '.join(f'{n:.6f}' for n in matrix)
                self.commands.append(f'q /Light gs {coords} cm {shade} Q')

    def line(self, x, y, rgb, width):
        colour = ' '.join(f'{channel / 255:.4f}' for channel in rgb)
        path = ' '.join(f'{a:.3f} {b:.3f} {"l" if i else "m"}' for i, (a, b) in enumerate(zip(x, y)))
        self.commands.append(f'{colour} RG {width} w 1 j {path} S')

    def save(self, path):
        resources = ' '.join(f'/S{i + 1} {i + 5} 0 R' for i in range(len(self.shadings)))
        objects = [
            b'<</Type /Catalog /Pages 2 0 R>>',
            b'<</Type /Pages /Kids [3 0 R] /Count 1>>',
            (
                f'<</Type /Page /Parent 2 0 R /MediaBox [{self.box}] /Contents 4 0 R '
                f'/Resources <</ExtGState <</Light <</BM /Lighten>>>> /Shading <<{resources}>>>>>>'
            ).encode(),
            stream('\n'.join(self.commands).encode()),
            *self.shadings,
        ]
        pdf = bytearray(b'%PDF-1.5\n%\xe2\xe3\xcf\xd3\n')
        offsets = []
        for i, obj in enumerate(objects, 1):
            offsets.append(len(pdf))
            pdf.extend(f'{i} 0 obj\n'.encode() + obj + b'\nendobj\n')
        xref = len(pdf)
        count = len(objects) + 1
        pdf.extend(f'xref\n0 {count}\n0000000000 65535 f \n'.encode())
        for offset in offsets:
            pdf.extend(f'{offset:010d} 00000 n \n'.encode())
        pdf.extend(f'trailer\n<</Size {count} /Root 1 0 R>>\nstartxref\n{xref}\n%%EOF\n'.encode())
        path.write_bytes(pdf)


def circle(n):
    """Angular nodes with exactly matching endpoints at the seam."""
    phase = np.linspace(0, 2 * np.pi, n + 1)
    phase[-1] = 0
    return np.cos(phase), np.sin(phase)
