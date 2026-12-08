"""Local-only photo inspection aid; writes measurements/observations, never copies photos.

Optional: requires the builder's ignored references/hull.jpeg and hull2.jpeg.
The warm-pixel row trace is NOT calibrated photogrammetry or a hull measurement.
"""
import json,hashlib
from pathlib import Path
from PIL import Image,ImageOps
ROOT=Path(__file__).resolve().parents[1]
paths=[ROOT/'references/hull.jpeg',ROOT/'references/hull2.jpeg']
sources=[]
for path in paths:
    im=ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    sources.append(dict(file=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pixel_dimensions=list(im.size)))
im=ImageOps.exif_transpose(Image.open(paths[0])).convert('RGB')
def width_at(y):
    xs=[]
    for x in range(420,700):
        r,g,b=im.getpixel((x,y))
        if r>150 and g>130 and b>100 and r-g>9 and g-b>8:xs.append(x)
    return max(xs)-min(xs) if xs else 0
rows=[(y,width_at(y)) for y in range(100,1301)]
# An isolated warm floor patch inflates the absolute maximum. A robust 95th
# percentile gives the broad central wood width without splitting dark grain.
maximum=sorted(w for y,w in rows)[int(.95*len(rows))]
stations=json.loads((ROOT/'layout.json').read_text())['hull']['stations']
samples=[]
for t,w in stations[1:-1]:
    y=round(94+t*(1325-94));measured=width_at(y)
    samples.append(dict(station_fraction=t,photo_row_px=y,width_px=measured,
                        normalized_photo_width=round(measured/maximum,3),reference_width_fraction=w))
report=dict(sources=sources,reference_dimensions_mm=[711.2,120.65,38.1],
    method='Visual inspection of both photos; coarse warm-pixel silhouette row samples in hull.jpeg, ROI X=420..699 px. Approximate bow/stern image rows 94/1325. Width normalized to the 95th percentile row span (187 px); isolated warm floor pixels inflate the absolute maximum, while contiguous-run detection splits dark wood grain. No lens, perspective or parallax correction.',
    confidence='Qualitative shape comparison only; do not use normalized image widths as caliper dimensions or drilling authority.',
    observations=[
        'Overhead photo shows an uninterrupted wooden deck with a pointed upper end and a more rounded lower end, consistent with the adopted bow/stern convention.',
        'General breadth distribution and long central parallel body agree with the original reference. Stern appears fuller in the photo than the simplified source, especially in the final few percent of length.',
        'Oblique photo shows substantial solid wood thickness and a flat-looking deck; side/bottom finish is less faceted than the schematic underbody. It is not a full side-elevation measurement.',
        'Photographed grain and workshop perspective are consistent with natural timber, but do not establish deck flatness, exact half-breadths, wood species, thickness at individual holes or exact overall dimensions.',
        'No hull dimension or major assembly station was changed. Existing edge-clearance calculations remain relative to the original conservative reference, not a new physical fit proof.',
        'Private photos remain ignored and are not committed, embedded in PDFs or copied into render deliverables.'
    ],approximate_silhouette_samples=samples)
(ROOT/'validation/hull_photo_review.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
