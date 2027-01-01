"""IoU, non-maximum suppression, Dice, and average precision."""
import numpy as np
from sklearn.datasets import load_sample_image
from plot import *
# region nms
def iou(a, b):
    """Overlap divided by union. Boxes are [x1, y1, x2, y2]. a: (n,4), b: (m,4) -> (n,m)"""
    lo = np.maximum(a[:, None, :2], b[None, :, :2]); hi = np.minimum(a[:, None, 2:], b[None, :, 2:])
    inter = np.prod(np.clip(hi - lo, 0, None), -1)           # clip: no overlap means zero
    area = lambda x: np.prod(x[:, 2:] - x[:, :2], -1)
    return inter / (area(a)[:, None] + area(b)[None] - inter)

def nms(boxes, scores, limit=0.5):
    """Keep the most confident box, drop those that overlap it too much, repeat."""
    order, keep = np.argsort(-scores), []
    while len(order):
        best, rest = order[0], order[1:]; keep.append(int(best))
        order = rest[iou(boxes[[best]], boxes[rest])[0] <= limit]
    return keep
# endregion
if __name__ == "__main__":
    assert np.allclose(iou(np.array([[0, 0, 2, 2.]]), np.array([[1, 1, 3, 3.], [0, 0, 2, 2], [5, 5, 6, 6]])), [[1/7, 1, 0]])
    im = load_sample_image("flower.jpg")[40:400, 130:610]; rng = np.random.default_rng(0); t = np.array([130, 30, 355, 245.]); b = t + rng.normal(0, 16, (7, 4)); s = np.round(rng.uniform(.5, .97, 7), 2); k = nms(b, s); assert len(k) == 1
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.1))
    for a, ids, n in ((ax[0], range(7), "Raw output: 7 boxes"), (ax[1], k, "After suppression")):
        a.imshow(im); a.set(xticks=[], yticks=[]); a.grid(False); a.set_title(n, fontsize=12)
        for i in ids: x = b[i]; a.add_patch(plt.Rectangle(x[:2], *(x[2:] - x[:2]), fill=False, ec="#ffcf24", lw=2)); 
        a.axis("off")
    fig.savefig(OUT / "nms.jpg", dpi=170, bbox_inches="tight", facecolor="white", pil_kwargs={"quality": 78}); record("detect", kept=k)
