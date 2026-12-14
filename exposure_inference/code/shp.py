"""Minimal reader for polygon shapefiles: area-weighted centroids and dBase attributes."""
import struct
import numpy as np, pandas as pd


def centroids(path):
    b = open(path, 'rb').read(); pos = 100; out = []
    while pos < len(b):
        clen = struct.unpack('>i', b[pos + 4:pos + 8])[0] * 2; rec = b[pos + 8:pos + 8 + clen]; pos += 8 + clen
        if struct.unpack('<i', rec[:4])[0] not in (5, 15, 25):
            out.append((np.nan, np.nan)); continue
        nparts, npts = struct.unpack('<2i', rec[36:44])
        parts = list(struct.unpack('<%di' % nparts, rec[44:44 + 4 * nparts])) + [npts]
        pts = np.frombuffer(rec[44 + 4 * nparts:44 + 4 * nparts + 16 * npts], '<f8').reshape(-1, 2)
        A = cx = cy = 0.0
        for i in range(nparts):
            p = pts[parts[i]:parts[i + 1]]; x0, y0 = p[0]; x, y = p[:, 0] - x0, p[:, 1] - y0
            cr = x[:-1] * y[1:] - x[1:] * y[:-1]; a = cr.sum() / 2
            if a != 0:
                cx += ((x[:-1] + x[1:]) * cr).sum() / 6 + a * x0; cy += ((y[:-1] + y[1:]) * cr).sum() / 6 + a * y0; A += a
        out.append((cx / A, cy / A) if A else tuple(pts.mean(0)))
    return np.array(out)


def dbf(path, encoding='latin-1'):
    b = open(path, 'rb').read()
    n, hlen, rlen = struct.unpack('<IHH', b[4:12]); fields = []; p = 32
    while b[p] != 0x0D:
        fields.append((b[p:p + 11].split(b'\0')[0].decode(), b[p + 16])); p += 32
    rows = []
    for i in range(n):
        r = b[hlen + i * rlen:hlen + (i + 1) * rlen]; q = 1; row = {}
        for name, ln in fields:
            row[name] = r[q:q + ln].decode(encoding, 'replace').strip(); q += ln
        rows.append(row)
    return pd.DataFrame(rows)
